package main

import (
	"bufio"
	"bytes"
	"context"
	"crypto/rand"
	"crypto/sha256"
	"crypto/tls"
	"crypto/x509"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
	"regexp"
	"strings"
	"sync"
	"sync/atomic"
	"time"
)

const (
	envID = "ENV-Q3A-04-ISOLATED-01"
)

var (
	listenAddr    = flag.String("listen", "127.0.0.1:8443", "mTLS listen address")
	adminSocket   = flag.String("admin-socket", "", "Hydra Admin Unix socket path")
	tlsCert       = flag.String("tls-cert", "", "server certificate")
	tlsKey        = flag.String("tls-key", "", "server key")
	clientCA      = flag.String("client-ca", "", "client CA certificate")
	auditLog      = flag.String("audit-log", "", "append-only audit JSONL path")
	alertLog      = flag.String("alert-log", "", "owner-visible alert JSONL path")
	maxRespBytes  = flag.Int64("max-response-bytes", 8*1024*1024, "max backend response bytes")
	maxReqBytes   = flag.Int64("max-request-bytes", 1*1024*1024, "max request body bytes")
	auditTimeout  = flag.Duration("audit-timeout", 2*time.Second, "audit write confirmation timeout")
)

var (
	keySetNames = map[string]bool{
		"hydra.openid.id-token":  true,
		"hydra.jwt.access-token": true,
	}
	keySetCreateRE = regexp.MustCompile(`^/admin/keys/(hydra\.openid\.id-token|hydra\.jwt\.access-token)$`)
	keyDeleteRE    = regexp.MustCompile(`^/admin/keys/(hydra\.openid\.id-token|hydra\.jwt\.access-token)/([A-Za-z0-9._-]+)$`)
	ticketRE       = regexp.MustCompile(`^[A-Z0-9_-]{4,64}$`)
	publicJWKField = map[string]bool{"use": true, "kty": true, "kid": true, "alg": true, "x5c": true, "n": true, "e": true, "crv": true, "x": true, "y": true}
	privateJWKField = map[string]bool{"d": true, "p": true, "q": true, "dp": true, "dq": true, "qi": true, "oth": true, "k": true}
	knownRoles     = map[string]bool{"monitor-reader": true, "client-admin": true, "key-custodian": true, "key-deletion-operator": true, "break-glass": true}
	auditDegraded  atomic.Bool
	auditMu        sync.Mutex
	auditSeq       int64
	auditHash      = "genesis"
)

type auditEvent map[string]any

func newEventID() string {
	b := make([]byte, 8)
	if _, err := rand.Read(b); err != nil {
		return fmt.Sprintf("%d", time.Now().UnixNano())
	}
	return hex.EncodeToString(b)
}

func writeJSONLine(path string, ev auditEvent) error {
	b, err := json.Marshal(ev)
	if err != nil {
		return err
	}
	b = append(b, '\n')
	f, err := os.OpenFile(path, os.O_WRONLY|os.O_CREATE|os.O_APPEND, 0640)
	if err != nil {
		return err
	}
	defer f.Close()
	if _, err := f.Write(b); err != nil {
		return err
	}
	return f.Sync()
}

func computeAuditHash(prev string, ev auditEvent) string {
	b, _ := json.Marshal(ev)
	sum := sha256.Sum256([]byte(prev + "\n" + string(b)))
	return hex.EncodeToString(sum[:])
}

func initializeAudit() error {
	f, err := os.Open(*auditLog)
	if os.IsNotExist(err) {
		auditSeq = 0
		auditHash = "genesis"
		return nil
	}
	if err != nil {
		return err
	}
	defer f.Close()
	scanner := bufio.NewScanner(f)
	scanner.Buffer(make([]byte, 64*1024), 4*1024*1024)
	seq := int64(0)
	prev := "genesis"
	for scanner.Scan() {
		line := bytes.TrimSpace(scanner.Bytes())
		if len(line) == 0 {
			continue
		}
		var m map[string]json.RawMessage
		if err := json.Unmarshal(line, &m); err != nil {
			return fmt.Errorf("audit line %d invalid json: %w", seq+1, err)
		}
		var gotSeq int64
		if err := json.Unmarshal(m["seq"], &gotSeq); err != nil || gotSeq != seq+1 {
			return fmt.Errorf("audit line %d sequence mismatch", seq+1)
		}
		var gotPrev string
		if err := json.Unmarshal(m["prev_hash"], &gotPrev); err != nil || gotPrev != prev {
			return fmt.Errorf("audit line %d prev_hash mismatch", seq+1)
		}
		var gotHash string
		if err := json.Unmarshal(m["hash"], &gotHash); err != nil || gotHash == "" {
			return fmt.Errorf("audit line %d hash missing", seq+1)
		}
		delete(m, "hash")
		rawNoHash, _ := json.Marshal(m)
		sum := sha256.Sum256([]byte(prev + "\n" + string(rawNoHash)))
		want := hex.EncodeToString(sum[:])
		if gotHash != want {
			return fmt.Errorf("audit line %d hash mismatch", seq+1)
		}
		seq = gotSeq
		prev = gotHash
	}
	if err := scanner.Err(); err != nil {
		return err
	}
	auditSeq = seq
	auditHash = prev
	return nil
}

func recordAuditFailure(ev auditEvent, reason string) {
	log.Printf("AUDIT FAILURE request_id=%v role=%v method=%v path=%v reason=%s", ev["request_id"], ev["role"], ev["method"], ev["path"], reason)
	alert := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "env": envID, "phase": "audit_failure", "request_id": ev["request_id"], "role": ev["role"], "method": ev["method"], "path": ev["path"], "decision": "audit_unavailable", "reason": reason}
	_ = writeJSONLine(*alertLog, alert)
}

func appendAudit(ev auditEvent) error {
	auditMu.Lock()
	defer auditMu.Unlock()
	if auditDegraded.Load() {
		log.Printf("AUDIT DEGRADED request_id=%v role=%v path=%v", ev["request_id"], ev["role"], ev["path"])
		return errors.New("audit degraded")
	}
	seq := auditSeq + 1
	ev["seq"] = seq
	ev["prev_hash"] = auditHash
	delete(ev, "hash")
	h := computeAuditHash(auditHash, ev)
	ev["hash"] = h
	ch := make(chan error, 1)
	go func() { ch <- writeJSONLine(*auditLog, ev) }()
	select {
	case err := <-ch:
		if err != nil {
			auditDegraded.Store(true)
			recordAuditFailure(ev, "audit_write_failed: "+err.Error())
			return err
		}
		auditSeq = seq
		auditHash = h
		return nil
	case <-time.After(*auditTimeout):
		auditDegraded.Store(true)
		recordAuditFailure(ev, "audit_write_confirmation_timeout")
		return errors.New("audit write confirmation timeout")
	}
}

func appendAlert(ev auditEvent) error {
	return writeJSONLine(*alertLog, ev)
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
	if strings.Contains(raw, "/../") || strings.HasSuffix(raw, "/..") {
		return "", false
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

func authorize(role, method, p string, h http.Header) (allowed bool, reason string, sensitive bool) {
	sensitive = isSensitivePath(p)
	switch role {
	case "monitor-reader":
		if method == http.MethodGet && (p == "/version" || p == "/health/alive" || p == "/health/ready") {
			return true, "monitor-read", false
		}
		return false, "monitor role cannot access admin resources", sensitive
	case "client-admin":
		if p == "/admin/clients" || (strings.HasPrefix(p, "/admin/clients/") && !strings.Contains(strings.TrimPrefix(p, "/admin/clients/"), "/")) {
			if method == http.MethodGet || method == http.MethodPost || method == http.MethodPut || method == http.MethodDelete {
				return true, "client-admin", sensitive
			}
		}
		return false, "client-admin route or method not allowed", sensitive
	case "key-custodian":
		if method == http.MethodPost && keySetCreateRE.MatchString(p) {
			return true, "key-create-cleaned", true
		}
		return false, "key-custodian only allows POST /admin/keys/{set}", sensitive
	case "key-deletion-operator":
		if method == http.MethodDelete && keyDeleteRE.MatchString(p) {
			ticket := h.Get("X-Change-Ticket")
			if ticketRE.MatchString(ticket) {
				return true, "key-delete-ticketed", true
			}
			return false, "missing or invalid X-Change-Ticket", true
		}
		return false, "key-deletion-operator only allows DELETE /admin/keys/{set}/{kid} with ticket", sensitive
	case "break-glass":
		return false, "break-glass disabled in lab default policy", sensitive
	default:
		return false, "unknown role", sensitive
	}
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

func main() {
	flag.Parse()
	if *adminSocket == "" || *tlsCert == "" || *tlsKey == "" || *clientCA == "" || *auditLog == "" || *alertLog == "" {
		log.Fatal("missing required flags")
	}
	caPEM, err := os.ReadFile(*clientCA)
	if err != nil {
		log.Fatalf("read client CA: %v", err)
	}
	pool := x509.NewCertPool()
	if !pool.AppendCertsFromPEM(caPEM) {
		log.Fatal("invalid client CA")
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
	if err := initializeAudit(); err != nil {
		auditDegraded.Store(true)
		log.Printf("AUDIT INTEGRITY CHECK FAILED env=%s: %v", envID, err)
		_ = writeJSONLine(*alertLog, auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "env": envID, "phase": "audit_failure", "decision": "audit_unavailable", "reason": "integrity_check_failed: " + err.Error()})
	} else {
		log.Printf("audit initialized env=%s seq=%d hash=%s", envID, auditSeq, auditHash)
	}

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
			_ = appendAudit(ev)
			_ = appendAlert(ev)
			writeJSONError(w, http.StatusBadRequest, "invalid_path", reqID)
			return
		}
		allowed, reason, sensitive := authorize(role, r.Method, p, r.Header)
		ev := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "event_id": reqID, "env": envID, "phase": "request", "role": role, "method": r.Method, "path": p, "decision": "allow", "reason": reason, "request_id": reqID, "change_ticket": r.Header.Get("X-Change-Ticket"), "remote_addr": r.RemoteAddr}
		if !allowed {
			ev["decision"] = "deny"
			ev["status"] = 403
			if sensitive || strings.HasPrefix(p, "/admin/keys") {
				if err := appendAudit(ev); err != nil {
					auditDegraded.Store(true)
					writeJSONError(w, http.StatusServiceUnavailable, "audit_unavailable", reqID)
					return
				}
				_ = appendAlert(ev)
			} else {
				_ = appendAudit(ev)
			}
			writeJSONError(w, http.StatusForbidden, reason, reqID)
			return
		}
		requiresAudit := sensitive || isSensitiveWrite(r.Method, p)
		if requiresAudit {
			ev["phase"] = "pre"
			if err := appendAudit(ev); err != nil {
				auditDegraded.Store(true)
				writeJSONError(w, http.StatusServiceUnavailable, "audit_unavailable", reqID)
				return
			}
			if err := appendAlert(ev); err != nil {
				auditDegraded.Store(true)
				writeJSONError(w, http.StatusServiceUnavailable, "alert_unavailable", reqID)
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
		cleaned := false
		if err == nil {
			defer resp.Body.Close()
			limit := *maxRespBytes
			respBody, rerr := io.ReadAll(io.LimitReader(resp.Body, limit+1))
			if rerr != nil || int64(len(respBody)) > limit {
				status = http.StatusBadGateway
				writeJSONError(w, http.StatusBadGateway, "backend_response_too_large_or_unreadable", reqID)
			} else if r.Method == http.MethodPost && strings.HasPrefix(p, "/admin/keys/") {
				if resp.StatusCode != http.StatusOK && resp.StatusCode != http.StatusCreated {
					status = http.StatusBadGateway
					writeJSONError(w, http.StatusBadGateway, "backend_error_response_not_forwarded", reqID)
				} else if cleanedBody, cerr := cleanKeySetResponse(respBody); cerr != nil {
					status = http.StatusBadGateway
					writeJSONError(w, http.StatusBadGateway, "response_cleaning_failed_closed", reqID)
				} else {
					cleaned = true
					status = resp.StatusCode
					w.Header().Set("Content-Type", "application/json")
					w.Header().Set("Cache-Control", "no-store")
					w.Header().Set("X-Response-Cleaned", "true")
					w.Header().Set("X-Request-Id", reqID)
					w.WriteHeader(status)
					_, _ = w.Write(cleanedBody)
				}
			} else {
				status = resp.StatusCode
				for _, h := range []string{"Content-Type", "Cache-Control", "Location"} {
					if v := resp.Header.Get(h); v != "" {
						w.Header().Set(h, v)
					}
				}
				w.Header().Set("X-Request-Id", reqID)
				w.WriteHeader(status)
				_, _ = w.Write(respBody)
			}
		} else {
			writeJSONError(w, http.StatusBadGateway, "backend_unavailable", reqID)
		}
		if requiresAudit {
			post := auditEvent{"ts": time.Now().UTC().Format(time.RFC3339Nano), "event_id": reqID, "env": envID, "phase": "result", "role": role, "method": r.Method, "path": p, "decision": "allowed_result", "reason": reason, "status": status, "request_id": reqID, "cleaned": cleaned, "duration_ms": time.Since(start).Milliseconds()}
			if werr := appendAudit(post); werr != nil {
				auditDegraded.Store(true)
				log.Printf("post-audit failure request_id=%s: %v", reqID, werr)
			} else if sensitive {
				_ = appendAlert(post)
			}
		} else {
			ev["phase"] = "result"
			ev["status"] = status
			ev["duration_ms"] = time.Since(start).Milliseconds()
			_ = appendAudit(ev)
		}
	})

	server := &http.Server{
		Addr:              *listenAddr,
		Handler:           handler,
		TLSConfig:         &tls.Config{Certificates: []tls.Certificate{cert}, ClientAuth: tls.RequireAndVerifyClientCert, ClientCAs: pool, MinVersion: tls.VersionTLS12},
		ReadHeaderTimeout: 5 * time.Second,
	}
	log.Printf("ENV=%s listening=%s admin_socket=%s", envID, *listenAddr, *adminSocket)
	if err := server.ListenAndServeTLS("", ""); err != nil {
		log.Fatal(err)
	}
}

func writeJSONError(w http.ResponseWriter, code int, msg, reqID string) {
	w.Header().Set("Content-Type", "application/json")
	w.Header().Set("Cache-Control", "no-store")
	w.WriteHeader(code)
	_ = json.NewEncoder(w).Encode(map[string]string{"error": msg, "request_id": reqID})
}
