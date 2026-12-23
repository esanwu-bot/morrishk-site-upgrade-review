package main

import (
	"net/http"
	"strings"
	"testing"
)

func TestCleanKeySetResponseRemovesPrivate(t *testing.T) {
	in := []byte(`{"keys":[{"use":"sig","kty":"RSA","kid":"k1","alg":"RS256","n":"abc","e":"AQAB","d":"private","p":"private","q":"private","dp":"private","dq":"private","qi":"private"}]}`)
	out, err := cleanKeySetResponse(in)
	if err != nil {
		t.Fatal(err)
	}
	s := string(out)
	for _, f := range []string{`"d"`, `"p"`, `"q"`, `"dp"`, `"dq"`, `"qi"`} {
		if strings.Contains(s, f) {
			t.Fatalf("private field %s leaked: %s", f, s)
		}
	}
	if !strings.Contains(s, `"kid":"k1"`) || !strings.Contains(s, `"n":"abc"`) {
		t.Fatalf("public fields missing: %s", s)
	}
}

func TestCleanFailsClosed(t *testing.T) {
	cases := map[string]string{
		"malformed":     `{"keys":[`,
		"top-extra":     `{"keys":[],"secret":"x"}`,
		"missing-keys":  `{}`,
		"empty":         `{"keys":[]}`,
		"unknown-field": `{"keys":[{"kty":"RSA","kid":"k","n":"n","e":"e","extra":"x"}]}`,
		"bad-type":      `{"keys":[{"kty":"RSA","kid":"k","n":123,"e":"e"}]}`,
		"missing-rsa":   `{"keys":[{"kty":"RSA","kid":"k","n":"n"}]}`,
		"missing-ec":    `{"keys":[{"kty":"EC","kid":"k","crv":"P-256"}]}`,
	}
	for name, in := range cases {
		if _, err := cleanKeySetResponse([]byte(in)); err == nil {
			t.Errorf("%s: expected error", name)
		}
	}
}

func TestPathValidation(t *testing.T) {
	bad := []string{"/admin/keys/../keys/hydra.openid.id-token", "/admin/keys/%2e%2e", "//admin/keys", "/admin/keys?x=1", "/admin/keys;foo", "/admin//keys", "admin/keys", "/debug/pprof/"}
	for _, p := range bad {
		if _, ok := validateRawPath(p); ok {
			t.Errorf("accepted bad path %q", p)
		}
	}
	good := []string{"/version", "/health/alive", "/admin/keys/hydra.openid.id-token", "/admin/clients"}
	for _, p := range good {
		if _, ok := validateRawPath(p); !ok {
			t.Errorf("rejected good path %q", p)
		}
	}
}

func TestRBAC(t *testing.T) {
	p := defaultPolicyForTests()
	h := http.Header{}
	if ok, _, _ := p.authorize("monitor-reader", "GET", "/version", h); !ok {
		t.Error("monitor-reader /version should pass")
	}
	if ok, _, _ := p.authorize("monitor-reader", "GET", "/admin/keys/hydra.openid.id-token", h); ok {
		t.Error("monitor-reader admin should fail")
	}
	if ok, _, _ := p.authorize("key-custodian", "POST", "/admin/keys/hydra.openid.id-token", h); !ok {
		t.Error("key-custodian create should pass")
	}
	if ok, _, _ := p.authorize("key-custodian", "GET", "/admin/keys/hydra.openid.id-token", h); ok {
		t.Error("key-custodian GET should fail")
	}
	if ok, _, _ := p.authorize("key-deletion-operator", "DELETE", "/admin/keys/hydra.openid.id-token/k1", h); ok {
		t.Error("delete without ticket should fail")
	}
	h.Set("X-Change-Ticket", "CHG-TEST-001")
	if ok, _, _ := p.authorize("key-deletion-operator", "DELETE", "/admin/keys/hydra.openid.id-token/k1", h); !ok {
		t.Error("delete with ticket should pass")
	}
	if ok, _, _ := p.authorize("break-glass", "GET", "/admin/keys", h); ok {
		t.Error("break-glass should be denied by default policy")
	}
}

func TestPolicyFailsClosedOnInvalidJSON(t *testing.T) {
	if _, err := parsePolicy([]byte(`{"default":"allow","roles":{}}`)); err == nil {
		t.Error("policy with default allow should be rejected")
	}
	if _, err := parsePolicy([]byte(`{"default":"deny","roles":{"monitor-reader":[{"methods":["GET"],"path_regex":"["}]}}`)); err == nil {
		t.Error("invalid regex policy should be rejected")
	}
}

func TestCleanRejectsNestedAndTruncated(t *testing.T) {
	cases := map[string]string{
		"nested-jwk":     `{"keys":[{"kty":"RSA","kid":"k","n":"n","e":"e","jwk":{"d":"private"}}]}`,
		"truncated":      `{"keys":[{"kty":"RSA","kid":"k","n":"n","e":"e"`,
		"partial-stream": `{"keys":[{"kty":"RSA"`,
	}
	for name, in := range cases {
		if _, err := cleanKeySetResponse([]byte(in)); err == nil {
			t.Errorf("%s: expected error", name)
		}
	}
}