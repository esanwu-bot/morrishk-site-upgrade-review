package main

import (
	"bufio"
	"bytes"
	"context"
	"crypto/rand"
	"crypto/tls"
	"crypto/x509"
	"encoding/hex"
	"encoding/json"
	"encoding/pem"
	"errors"
	"flag"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
	"regexp"
	"sort"
	"strings"
	"sync"
	"sync/atomic"
	"syscall"
	"time"
)

const envID = "ENV-Q3A-04-ISOLATED-01"

var (
	listenAddr   = flag.String("listen", "127.0.0.1:8443", "mTLS listen address")
	adminSocket  = flag.String("admin-socket", "", "Hydra Admin Unix socket path")
	tlsCert      = flag.String("tls-cert", "", "server certificate")
	tlsKey       = flag.String("tls-key", "", "server key")
	clientCA     = flag.String("client-ca", "", "client CA certificate")
	clientCRL    = flag.String("client-crl", "", "client certificate revocation list (PEM)")
	policyFile   = flag.String("policy-file", "", "RBAC policy JSON file")
	auditSocket  = flag.String("audit-socket", "", "append-only audit sink Unix socket")
	alertSocket  = flag.String("alert-socket", "", "owner alert sink Unix socket")
	maxRespBytes = flag.Int64("max-response-bytes", 8*1024*1024, "max backend response bytes")
	maxReqBytes  = flag.Int64("max-request-bytes", 1*1024*1024, "max request body bytes")
	auditTimeout = flag.Duration("audit-timeout", 2*time.Second, "audit/alert channel timeout")
)

var (
	keySetNames = map[string]bool{
		"hydra.openid.id-token":  true,
		"hydra.jwt.access-token": true,
	}
	keySetCreateRE  = regexp.MustCompile(`^/admin/keys/(hydra\.openid\.id-token|hydra\.jwt\.access-token)$`)
	keyDeleteRE     = regexp.MustCompile(`^/admin/keys/(hydra\.openid\.id-token|hydra\.jwt\.access-token)/([A-Za-z0-9._-]+)$`)
	ticketRE        = regexp.MustCompile(`^[A-Z0-9_-]{4,64}$`)
	publicJWKField  = map[string]bool{"use": true, "kty": true, "kid": true, "alg": true, "x5c": true, "n": true, "e": true, "crv": true, "x": true, "y": true}
	privateJWKField = map[string]bool{"d": true, "p": true, "q": true, "dp": true, "dq": true, "qi": true, "oth": true, "k": true}
	knownRoles      = map[string]bool{"monitor-reader": true, "client-admin": true, "key-custodian": true, "key-deletion-operator": true, "break-glass": true}
	auditDegraded   atomic.Bool
	auditMu         sync.Mutex
)

type auditEvent map[string]any

func newEventID() string {
	b := make([]byte, 8)
	if _, err := rand.Read(b); err != nil {
		return fmt.Sprintf("%d", time.Now().UnixNano())
	}
	return hex.EncodeToString(b)
}

func disableCoreDumps() {
	_, _, errno := syscall.Syscall6(syscall.SYS_PRCTL, 4 /* PR_SET_DUMPABLE */, 0, 0, 0, 0, 0)
	if errno != 0 {
		log.Printf("coredump disable failed: %v", errno)
	} else {
		log.Printf("coredump policy: PR_SET_DUMPABLE=0 (core dumps disabled for proxy process)")
	}
}

func sinkRoundTrip(socket string, req map[string]any, timeout time.Duration) (map[string]any, error) {
	d := net.Dialer{Timeout: timeout}
	conn, err := d.Dial("unix", socket)
	if err != nil {
		return nil, err
	}
	defer conn.Close()
	_ = conn.SetDeadline(time.Now().Add(timeout))
	b, err := json.Marshal(req)
	if err != nil {
		return nil, err
	}
	b = append(b, '\n')
	if _, err := conn.Write(b); err != nil {
		return nil, err
	}
	sc := bufio.NewScanner(conn)
	sc.Buffer(make([]byte, 64*1024), 4*1024*1024)
	if !sc.Scan() {
		if err := sc.Err(); err != nil {
			return nil, err
		}
		return nil, errors.New("empty sink response")
	}
	var resp map[string]any
	if err := json.Unmarshal(sc.Bytes(), &resp); err != nil {
		return nil, err
	}
	ok, _ := resp["ok"].(bool)
	if !ok {
		msg, _ := resp["error"].(string)
		if msg == "" {
			msg = "sink rejected request"
		}
		return resp, errors.New(msg)
	}
	return resp, nil
}

func appendAudit(ev auditEvent) (int64, string, error) {
	auditMu.Lock()
	defer auditMu.Unlock()
	if auditDegraded.Load() {
		log.Printf("AUDIT DEGRADED request_id=%v role=%v path=%v", ev["request_id"], ev["role"], ev["path"])
		return 0, "", errors.New("audit degraded")
	}
	resp, err := sinkRoundTrip(*auditSocket, map[string]any{"op": "append", "event": map[string]any(ev)}, *auditTimeout)
	if err != nil {
		auditDegraded.Store(true)
		recordAuditFailure(ev, "audit_append_failed: "+err.Error())
		return 0, "", err
	}
	seq, _ := resp["seq"].(float64)
	hash, _ := resp["hash"].(string)
	return int64(seq), hash, nil
}

func sendOwnerAlert(alert auditEvent) (int64, string, error) {
	resp, err := sinkRoundTrip(*alertSocket, map[string]any{"op": "append", "alert": map[string]any(alert)}, *auditTimeout)
	if err != nil {
		return 0, "", err
	}
	seq, _ := resp["seq"].(float64)
	hash, _ := resp["hash"].(string)
	return int64(seq), hash, nil
}

func appendAlert(ev auditEvent) error {
	seq, hash, err := sendOwnerAlert(ev)
	if err != nil {
		log.Printf("OWNER ALERT FAILED request_id=%v phase=%v reason=%v err=%v", ev["request_id"], ev["phase"], ev["reason"], err)
		return err
	}
	log.Printf("OWNER_ALERT_ACK request_id=%v phase=%v seq=%d hash=%s", ev["request_id"], ev["phase"], seq, hash)
	return nil
}

func recordAuditFailure(ev auditEvent, reason string) {
	log.Printf("AUDIT FAILURE request_id=%v role=%v method=%v path=%v reason=%s", ev["request_id"], ev["role"], ev["method"], ev["path"], reason)
	alert := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "env": envID, "phase": "audit_failure", "request_id": ev["request_id"], "role": ev["role"], "method": ev["method"], "path": ev["path"], "decision": "audit_unavailable", "reason": reason}
	_ = appendAlert(alert)
}

func verifyAuditAtStartup() {
	resp, err := sinkRoundTrip(*auditSocket, map[string]any{"op": "verify"}, *auditTimeout)
	if err != nil {
		auditDegraded.Store(true)
		log.Printf("AUDIT INTEGRITY/AVAILABILITY CHECK FAILED env=%s: %v", envID, err)
		recordAuditFailure(auditEvent{"request_id": "startup", "role": "system", "method": "-", "path": "-"}, "startup_audit_verify_failed: "+err.Error())
		return
	}
	seq, _ := resp["seq"].(float64)
	hash, _ := resp["hash"].(string)
	lines, _ := resp["lines"].(float64)
	log.Printf("audit initialized env=%s seq=%d hash=%s lines=%d", envID, int64(seq), hash, int64(lines))
	if raw, ok := resp["dangling_pre"].([]any); ok && len(raw) > 0 {
		ids := make([]string, 0, len(raw))
		for _, v := range raw {
			if s, ok := v.(string); ok {
				ids = append(ids, s)
			}
		}
		sort.Strings(ids)
		log.Printf("RECOVERY_GAP dangling_pre=%s", strings.Join(ids, ","))
		_ = appendAlert(auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "env": envID, "phase": "recovery_gap", "decision": "interrupted_operation_detected", "request_id": strings.Join(ids, ","), "reason": "pre_audit_without_result_after_restart"})
	}
}

func validateRawPath(raw string) (string, bool) {
	if raw == "" || !strings.HasPrefix(raw, "/") {
		return "", false
	}
	if strings.ContainsAny(raw, "?%\\;") || strings.Contains(raw, "//") || strings.Contains(raw, "..") {
		return "", false
	}
	for _, r := range raw {
		if r < 0x20 || r > 0x7e {
			return "", false
		}
	}
	if raw == "/version" || strings.HasPrefix(raw, "/health/") || strings.HasPrefix(raw, "/admin/") {
		return raw, true
	}
	return "", false
}

func isSensitivePath(p string) bool {
	return strings.HasPrefix(p, "/admin/keys") || strings.HasPrefix(p, "/admin/clients")
}

func isSensitiveWrite(method, p string) bool {
	if strings.HasPrefix(p, "/admin/keys") {
		return true
	}
	if strings.HasPrefix(p, "/admin/clients") && method != http.MethodGet && method != http.MethodHead {
		return true
	}
	return false
}

type policyRule struct {
	Methods             []string `json:"methods"`
	PathRegex           string   `json:"path_regex"`
	RequireChangeTicket bool     `json:"require_change_ticket,omitempty"`
	re                  *regexp.Regexp
}

type rbacPolicy struct {
	Default string                  `json:"default"`
	Roles   map[string][]policyRule `json:"roles"`
}

const defaultPolicyJSON = `{
  "default": "deny",
  "roles": {
    "monitor-reader": [
      {"methods":["GET"],"path_regex":"^/(version|health/alive|health/ready)$"}
    ],
    "client-admin": [
      {"methods":["GET","POST","PUT","DELETE"],"path_regex":"^/admin/clients$"},
      {"methods":["GET","POST","PUT","DELETE"],"path_regex":"^/admin/clients/[^/]+$"}
    ],
    "key-custodian": [
      {"methods":["POST"],"path_regex":"^/admin/keys/(hydra\\.openid\\.id-token|hydra\\.jwt\\.access-token)$"}
    ],
    "key-deletion-operator": [
      {"methods":["DELETE"],"path_regex":"^/admin/keys/(hydra\\.openid\\.id-token|hydra\\.jwt\\.access-token)/[A-Za-z0-9._-]+$","require_change_ticket":true}
    ],
    "break-glass": []
  }
}`

func parsePolicy(b []byte) (*rbacPolicy, error) {
	var p rbacPolicy
	dec := json.NewDecoder(bytes.NewReader(b))
	dec.DisallowUnknownFields()
	if err := dec.Decode(&p); err != nil {
		return nil, fmt.Errorf("parse policy: %w", err)
	}
	if p.Default != "deny" {
		return nil, errors.New("policy default must be deny")
	}
	if len(p.Roles) == 0 {
		return nil, errors.New("policy has no roles")
	}
	for role, rules := range p.Roles {
		for i := range rules {
			if len(rules[i].Methods) == 0 || rules[i].PathRegex == "" {
				return nil, fmt.Errorf("role %s rule %d incomplete", role, i)
			}
			re, err := regexp.Compile(rules[i].PathRegex)
			if err != nil {
				return nil, fmt.Errorf("role %s rule %d regex: %w", role, i, err)
			}
			rules[i].re = re
		}
		p.Roles[role] = rules
	}
	return &p, nil
}

func loadPolicy(path string) (*rbacPolicy, error) {
	b, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	return parsePolicy(b)
}

func (p *rbacPolicy) authorize(role, method, path string, h http.Header) (allowed bool, reason string, sensitive bool) {
	sensitive = isSensitivePath(path)
	rules, ok := p.Roles[role]
	if !ok {
		return false, "unknown role or role absent from policy", sensitive
	}
	for _, r := range rules {
		methodOK := false
		for _, m := range r.Methods {
			if m == method {
				methodOK = true
				break
			}
		}
		if !methodOK || r.re == nil || !r.re.MatchString(path) {
			continue
		}
		if r.RequireChangeTicket {
			ticket := h.Get("X-Change-Ticket")
			if !ticketRE.MatchString(ticket) {
				return false, "missing or invalid X-Change-Ticket", sensitive
			}
		}
		return true, role + "-policy-match", sensitive
	}
	return false, "policy default deny: no matching rule", sensitive
}

func defaultPolicyForTests() *rbacPolicy {
	p, err := parsePolicy([]byte(defaultPolicyJSON))
	if err != nil {
		panic(err)
	}
	return p
}

func deriveRole(r *http.Request) string {
	if r.TLS == nil || len(r.TLS.PeerCertificates) == 0 {
		return ""
	}
	c := r.TLS.PeerCertificates[0]
	role := c.Subject.CommonName
	if !knownRoles[role] {
		return role
	}
	expectedURI := "spiffe://od-q3a-04-isolated-01/role/" + role
	for _, u := range c.URIs {
		if u.String() == expectedURI {
			return role
		}
	}
	return "unknown-role"
}

func cleanKeySetResponse(body []byte) ([]byte, error) {
	var top map[string]json.RawMessage
	if err := json.Unmarshal(body, &top); err != nil {
		return nil, fmt.Errorf("invalid json: %w", err)
	}
	if len(top) != 1 {
		return nil, errors.New("unexpected top-level fields")
	}
	rawKeys, ok := top["keys"]
	if !ok {
		return nil, errors.New("missing keys")
	}
	var arr []json.RawMessage
	if err := json.Unmarshal(rawKeys, &arr); err != nil {
		return nil, fmt.Errorf("keys is not array: %w", err)
	}
	if len(arr) == 0 {
		return nil, errors.New("empty key set")
	}
	cleaned := make([]map[string]any, 0, len(arr))
	for _, item := range arr {
		var m map[string]json.RawMessage
		if err := json.Unmarshal(item, &m); err != nil {
			return nil, fmt.Errorf("jwk is not object: %w", err)
		}
		out := map[string]any{}
		for f, raw := range m {
			if privateJWKField[f] {
				continue
			}
			if !publicJWKField[f] {
				return nil, fmt.Errorf("unknown JWK field: %s", f)
			}
			if f == "x5c" {
				var xs []string
				if err := json.Unmarshal(raw, &xs); err != nil {
					return nil, fmt.Errorf("x5c invalid: %w", err)
				}
				out[f] = xs
				continue
			}
			var s string
			if err := json.Unmarshal(raw, &s); err != nil {
				return nil, fmt.Errorf("field %s not string: %w", f, err)
			}
			out[f] = s
		}
		kty, _ := out["kty"].(string)
		kid, _ := out["kid"].(string)
		if kty == "" || kid == "" {
			return nil, errors.New("missing kty or kid")
		}
		switch kty {
		case "RSA":
			n, _ := out["n"].(string)
			e, _ := out["e"].(string)
			if n == "" || e == "" {
				return nil, errors.New("RSA key missing n/e")
			}
		case "EC":
			crv, _ := out["crv"].(string)
			x, _ := out["x"].(string)
			y, _ := out["y"].(string)
			if crv == "" || x == "" || y == "" {
				return nil, errors.New("EC key missing crv/x/y")
			}
		default:
			return nil, fmt.Errorf("unexpected kty: %s", kty)
		}
		cleaned = append(cleaned, out)
	}
	return json.Marshal(map[string]any{"keys": cleaned})
}

func parseCRL(path string, caCert *x509.Certificate) (*x509.RevocationList, error) {
	b, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	block, _ := pem.Decode(b)
	if block == nil || block.Type != "X509 CRL" {
		return nil, errors.New("invalid CRL PEM")
	}
	crl, err := x509.ParseRevocationList(block.Bytes)
	if err != nil {
		return nil, err
	}
	if err := crl.CheckSignatureFrom(caCert); err != nil {
		return nil, fmt.Errorf("CRL signature invalid: %w", err)
	}
	now := time.Now()
	if now.Before(crl.ThisUpdate) {
		return nil, fmt.Errorf("CRL not yet valid: this_update=%s", crl.ThisUpdate)
	}
	if now.After(crl.NextUpdate) {
		return nil, fmt.Errorf("CRL expired: next_update=%s", crl.NextUpdate)
	}
	return crl, nil
}

func isRevoked(crl *x509.RevocationList, leaf *x509.Certificate) bool {
	for _, r := range crl.RevokedCertificateEntries {
		if r.SerialNumber != nil && leaf.SerialNumber != nil && r.SerialNumber.Cmp(leaf.SerialNumber) == 0 {
			return true
		}
	}
	return false
}

func buildTLSConfig(pool *x509.CertPool, caCert *x509.Certificate, cert tls.Certificate, crlPath string) *tls.Config {
	base := &tls.Config{
		Certificates: []tls.Certificate{cert},
		ClientAuth:   tls.RequireAndVerifyClientCert,
		ClientCAs:    pool,
		MinVersion:   tls.VersionTLS12,
	}
	base.GetConfigForClient = func(*tls.ClientHelloInfo) (*tls.Config, error) {
		crl, err := parseCRL(crlPath, caCert)
		if err != nil {
			return nil, fmt.Errorf("client CRL unavailable or invalid: %w", err)
		}
		cfg := base.Clone()
		cfg.GetConfigForClient = nil
		cfg.VerifyPeerCertificate = func(rawCerts [][]byte, verifiedChains [][]*x509.Certificate) error {
			if len(verifiedChains) == 0 || len(verifiedChains[0]) == 0 {
				return errors.New("client certificate did not build a verified chain")
			}
			leaf := verifiedChains[0][0]
			if isRevoked(crl, leaf) {
				return errors.New("client certificate revoked")
			}
			return nil
		}
		return cfg, nil
	}
	return base
}

func writeJSONError(w http.ResponseWriter, code int, msg, reqID string) {
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(map[string]string{"error": msg, "request_id": reqID})
}

func main() {
	flag.Parse()
	if *adminSocket == "" || *tlsCert == "" || *tlsKey == "" || *clientCA == "" || *clientCRL == "" || *policyFile == "" || *auditSocket == "" || *alertSocket == "" {
		log.Fatal("missing required flags")
	}
	disableCoreDumps()
	caPEM, err := os.ReadFile(*clientCA)
	if err != nil {
		log.Fatalf("read client CA: %v", err)
	}
	block, _ := pem.Decode(caPEM)
	if block == nil {
		log.Fatal("invalid client CA PEM")
	}
	caCert, err := x509.ParseCertificate(block.Bytes)
	if err != nil {
		log.Fatalf("parse client CA: %v", err)
	}
	pool := x509.NewCertPool()
	if !pool.AppendCertsFromPEM(caPEM) {
		log.Fatal("invalid client CA")
	}
	if _, err := parseCRL(*clientCRL, caCert); err != nil {
		log.Fatalf("startup CRL check failed: %v", err)
	}
	if _, err := loadPolicy(*policyFile); err != nil {
		log.Fatalf("startup policy check failed: %v", err)
	}
	cert, err := tls.LoadX509KeyPair(*tlsCert, *tlsKey)
	if err != nil {
		log.Fatalf("load server cert: %v", err)
	}
	transport := &http.Transport{
		DialContext: func(ctx context.Context, _, _ string) (net.Conn, error) {
			return (&net.Dialer{Timeout: 5 * time.Second}).DialContext(ctx, "unix", *adminSocket)
		},
		DisableCompression: true,
		DisableKeepAlives:  true,
		MaxIdleConns:       10,
		IdleConnTimeout:    30 * time.Second,
	}
	client := &http.Client{Transport: transport, Timeout: 30 * time.Second, CheckRedirect: func(req *http.Request, via []*http.Request) error { return http.ErrUseLastResponse }}
	verifyAuditAtStartup()

	handler := http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		role := deriveRole(r)
		reqID := newEventID()
		raw := r.RequestURI
		if raw == "" {
			raw = r.URL.RequestURI()
		}
		p, pathOK := validateRawPath(raw)
		if !pathOK {
			ev := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "event_id": reqID, "env": envID, "phase": "request", "role": role, "method": r.Method, "path": raw, "decision": "deny", "reason": "invalid_path_or_query", "status": 400, "request_id": reqID}
			_, _, _ = appendAudit(ev)
			writeJSONError(w, http.StatusBadRequest, "invalid_path", reqID)
			return
		}
		policy, perr := loadPolicy(*policyFile)
		if perr != nil {
			ev := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "event_id": reqID, "env": envID, "phase": "request", "role": role, "method": r.Method, "path": p, "decision": "deny", "reason": "policy_unavailable: " + perr.Error(), "status": 503, "request_id": reqID}
			_, _, _ = appendAudit(ev)
			writeJSONError(w, http.StatusServiceUnavailable, "policy_unavailable", reqID)
			return
		}
		allowed, reason, sensitive := policy.authorize(role, r.Method, p, r.Header)
		ev := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "event_id": reqID, "env": envID, "phase": "request", "role": role, "method": r.Method, "path": p, "decision": "allow", "reason": reason, "request_id": reqID, "change_ticket": r.Header.Get("X-Change-Ticket"), "remote_addr": r.RemoteAddr}
		if !allowed {
			ev["decision"] = "deny"
			ev["status"] = 403
			if sensitive {
				if _, _, err := appendAudit(ev); err != nil {
					writeJSONError(w, http.StatusServiceUnavailable, "audit_unavailable", reqID)
					return
				}
				if err := appendAlert(ev); err != nil {
					writeJSONError(w, http.StatusServiceUnavailable, "owner_alert_unavailable", reqID)
					return
				}
			} else {
				_, _, _ = appendAudit(ev)
			}
			writeJSONError(w, http.StatusForbidden, reason, reqID)
			return
		}
		requiresAudit := sensitive || isSensitiveWrite(r.Method, p)
		if requiresAudit {
			ev["phase"] = "pre"
			aseq, ahash, err := appendAudit(ev)
			if err != nil {
				writeJSONError(w, http.StatusServiceUnavailable, "audit_unavailable", reqID)
				return
			}
			log.Printf("AUDIT_APPEND_OK phase=pre request_id=%s seq=%d hash=%s", reqID, aseq, ahash)
			if err := appendAlert(ev); err != nil {
				post := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "event_id": reqID, "env": envID, "phase": "result", "role": role, "method": r.Method, "path": p, "decision": "deny", "reason": "owner_alert_unavailable", "status": 503, "request_id": reqID}
				_, _, _ = appendAudit(post)
				writeJSONError(w, http.StatusServiceUnavailable, "owner_alert_unavailable", reqID)
				return
			}
		}

		body, err := io.ReadAll(io.LimitReader(r.Body, *maxReqBytes+1))
		if err != nil || int64(len(body)) > *maxReqBytes {
			writeJSONError(w, http.StatusRequestEntityTooLarge, "request_too_large", reqID)
			return
		}
		backendURL := "http://localhost" + p
		backendReq, err := http.NewRequestWithContext(r.Context(), r.Method, backendURL, bytes.NewReader(body))
		if err != nil {
			writeJSONError(w, http.StatusBadRequest, "invalid_request", reqID)
			return
		}
		if ct := r.Header.Get("Content-Type"); ct != "" {
			backendReq.Header.Set("Content-Type", ct)
		}
		backendReq.Header.Set("X-Request-Id", reqID)
		backendReq.Host = "localhost"

		resp, err := client.Do(backendReq)
		status := http.StatusBadGateway
		errCode := "backend_unavailable"
		cleaned := false
		var respBody []byte
		var respHeaders http.Header
		if err == nil {
			defer resp.Body.Close()
			limit := *maxRespBytes
			var rerr error
			respBody, rerr = io.ReadAll(io.LimitReader(resp.Body, limit+1))
			if rerr != nil || int64(len(respBody)) > limit {
				status = http.StatusBadGateway
				errCode = "backend_response_too_large_or_unreadable"
				respBody = nil
			} else if r.Method == http.MethodPost && strings.HasPrefix(p, "/admin/keys/") {
				if resp.StatusCode != http.StatusOK && resp.StatusCode != http.StatusCreated {
					status = http.StatusBadGateway
					errCode = "backend_error_response_not_forwarded"
					respBody = nil
				} else if cleanedBody, cerr := cleanKeySetResponse(respBody); cerr != nil {
					status = http.StatusBadGateway
					errCode = "response_cleaning_failed_closed"
					respBody = nil
				} else {
					cleaned = true
					status = resp.StatusCode
					respBody = cleanedBody
					respHeaders = http.Header{}
					respHeaders.Set("Content-Type", "application/json")
					respHeaders.Set("Cache-Control", "no-store")
					respHeaders.Set("X-Response-Cleaned", "true")
				}
			} else {
				status = resp.StatusCode
				respHeaders = http.Header{}
				for _, h := range []string{"Content-Type", "Cache-Control", "Location"} {
					if v := resp.Header.Get(h); v != "" {
						respHeaders.Set(h, v)
					}
				}
			}
		} else {
			status = http.StatusBadGateway
			respBody = nil
		}

		if requiresAudit {
			post := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "event_id": reqID, "env": envID, "phase": "result", "role": role, "method": r.Method, "path": p, "decision": "allowed_result", "reason": reason, "status": status, "request_id": reqID, "cleaned": cleaned, "duration_ms": time.Since(start).Milliseconds()}
			if !allowed {
				post["decision"] = "deny"
			}
			sseq, shash, aerr := appendAudit(post)
			if aerr != nil {
				writeJSONError(w, http.StatusServiceUnavailable, "audit_unavailable_after_execution", reqID)
				return
			}
			log.Printf("AUDIT_APPEND_OK phase=result request_id=%s seq=%d hash=%s", reqID, sseq, shash)
			if sensitive {
				if err := appendAlert(post); err != nil {
					writeJSONError(w, http.StatusServiceUnavailable, "owner_alert_unavailable_after_execution", reqID)
					return
				}
			}
		} else {
			ev["phase"] = "result"
			ev["status"] = status
			ev["duration_ms"] = time.Since(start).Milliseconds()
			_, _, _ = appendAudit(ev)
		}

		if respHeaders != nil {
			for k, vals := range respHeaders {
				for _, v := range vals {
					w.Header().Add(k, v)
				}
			}
		}
		w.Header().Set("X-Request-Id", reqID)
		if respBody == nil && status == http.StatusBadGateway {
			writeJSONError(w, status, errCode, reqID)
			return
		}
		w.WriteHeader(status)
		if len(respBody) > 0 {
			_, _ = w.Write(respBody)
		}
	})

	tlsConfig := buildTLSConfig(pool, caCert, cert, *clientCRL)
	server := &http.Server{
		Addr:              *listenAddr,
		Handler:           handler,
		TLSConfig:         tlsConfig,
		ReadHeaderTimeout: 5 * time.Second,
	}
	log.Printf("ENV=%s listening=%s admin_socket=%s audit_socket=%s alert_socket=%s", envID, *listenAddr, *adminSocket, *auditSocket, *alertSocket)
	if err := server.ListenAndServeTLS("", ""); err != nil {
		log.Fatal(err)
	}
}
