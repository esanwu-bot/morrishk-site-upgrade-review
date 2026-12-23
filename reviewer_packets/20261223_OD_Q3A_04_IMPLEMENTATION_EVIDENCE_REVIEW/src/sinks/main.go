package main

import (
	"bufio"
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"log"
	"net"
	"os"
	"os/signal"
	"path/filepath"
	"sort"
	"strings"
	"sync"
	"syscall"
)

type request struct {
	Op    string               `json:"op"`
	Event map[string]interface{} `json:"event,omitempty"`
	Alert map[string]interface{} `json:"alert,omitempty"`
}

type response struct {
	OK           bool     `json:"ok"`
	Error        string   `json:"error,omitempty"`
	Seq          int64    `json:"seq,omitempty"`
	Hash         string   `json:"hash,omitempty"`
	Lines        int      `json:"lines,omitempty"`
	DanglingPre  []string `json:"dangling_pre,omitempty"`
	IntegrityOK  bool     `json:"integrity_ok,omitempty"`
}

type store struct {
	mu       sync.Mutex
	file     string
	seq      int64
	hash     string
	lines    int
	loadErr  error
	kind     string
}

func computeHash(prev string, ev map[string]interface{}) string {
	b, _ := json.Marshal(ev)
	sum := sha256.Sum256([]byte(prev + "\n" + string(b)))
	return hex.EncodeToString(sum[:])
}

func openStore(file, kind string) *store {
	s := &store{file: file, hash: "genesis", kind: kind}
	if err := os.MkdirAll(filepath.Dir(file), 0700); err != nil {
		s.loadErr = err
		return s
	}
	f, err := os.Open(file)
	if os.IsNotExist(err) {
		return s
	}
	if err != nil {
		s.loadErr = err
		return s
	}
	defer f.Close()
	sc := bufio.NewScanner(f)
	sc.Buffer(make([]byte, 64*1024), 16*1024*1024)
	seq := int64(0)
	prev := "genesis"
	lines := 0
	for sc.Scan() {
		raw := strings.TrimSpace(sc.Text())
		if raw == "" {
			continue
		}
		lines++
		dec := json.NewDecoder(strings.NewReader(raw))
		dec.UseNumber()
		var m map[string]interface{}
		if err := dec.Decode(&m); err != nil {
			s.loadErr = fmt.Errorf("line %d invalid json: %w", lines, err)
			return s
		}
		gotSeq, err := jsonNumberInt(m["seq"])
		if err != nil || gotSeq != seq+1 {
			s.loadErr = fmt.Errorf("line %d sequence mismatch", lines)
			return s
		}
		gotPrev, _ := m["prev_hash"].(string)
		if gotPrev != prev {
			s.loadErr = fmt.Errorf("line %d prev_hash mismatch", lines)
			return s
		}
		gotHash, _ := m["hash"].(string)
		if gotHash == "" {
			s.loadErr = fmt.Errorf("line %d hash missing", lines)
			return s
		}
		delete(m, "hash")
		want := computeHash(prev, m)
		if gotHash != want {
			s.loadErr = fmt.Errorf("line %d hash mismatch", lines)
			return s
		}
		seq = gotSeq
		prev = gotHash
	}
	if err := sc.Err(); err != nil {
		s.loadErr = err
		return s
	}
	s.seq = seq
	s.hash = prev
	s.lines = lines
	return s
}

func jsonNumberInt(v interface{}) (int64, error) {
	switch n := v.(type) {
	case json.Number:
		i, err := n.Int64()
		return i, err
	case float64:
		return int64(n), nil
	default:
		return 0, errors.New("not a number")
	}
}

func (s *store) appendEvent(ev map[string]interface{}) (int64, string, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.loadErr != nil {
		return 0, "", fmt.Errorf("integrity check failed: %w", s.loadErr)
	}
	seq := s.seq + 1
	ev["seq"] = seq
	ev["prev_hash"] = s.hash
	delete(ev, "hash")
	h := computeHash(s.hash, ev)
	ev["hash"] = h
	b, err := json.Marshal(ev)
	if err != nil {
		return 0, "", err
	}
	b = append(b, '\n')
	f, err := os.OpenFile(s.file, os.O_WRONLY|os.O_CREATE|os.O_APPEND, 0600)
	if err != nil {
		return 0, "", err
	}
	defer f.Close()
	if _, err := f.Write(b); err != nil {
		return 0, "", err
	}
	if err := f.Sync(); err != nil {
		return 0, "", err
	}
	s.seq = seq
	s.hash = h
	s.lines++
	return seq, h, nil
}

func (s *store) verify() (int64, string, int, []string, error) {
	s.mu.Lock()
	defer s.mu.Unlock()
	if s.loadErr != nil {
		return 0, "", 0, nil, s.loadErr
	}
	var dangling []string
	if s.kind == "audit" {
		f, err := os.Open(s.file)
		if err != nil {
			if !os.IsNotExist(err) {
				return 0, "", 0, nil, err
			}
		} else {
			defer f.Close()
			pre := map[string]bool{}
			res := map[string]bool{}
			sc := bufio.NewScanner(f)
			sc.Buffer(make([]byte, 64*1024), 16*1024*1024)
			for sc.Scan() {
				raw := strings.TrimSpace(sc.Text())
				if raw == "" {
					continue
				}
				var m map[string]interface{}
				dec := json.NewDecoder(strings.NewReader(raw))
				dec.UseNumber()
				if err := dec.Decode(&m); err != nil {
					continue
				}
				rid, _ := m["request_id"].(string)
				phase, _ := m["phase"].(string)
				if rid == "" {
					continue
				}
				if phase == "pre" {
					pre[rid] = true
				}
				if phase == "result" || phase == "post" {
					res[rid] = true
				}
			}
			for rid := range pre {
				if !res[rid] {
					dangling = append(dangling, rid)
				}
			}
			sort.Strings(dangling)
		}
	}
	return s.seq, s.hash, s.lines, dangling, nil
}

func peerUID(conn net.Conn) (uint32, error) {
	uc, ok := conn.(*net.UnixConn)
	if !ok {
		return 0, errors.New("not unix conn")
	}
	rc, err := uc.SyscallConn()
	if err != nil {
		return 0, err
	}
	var uid uint32
	var sockErr error
	err = rc.Control(func(fd uintptr) {
		cred, e := syscall.GetsockoptUcred(int(fd), syscall.SOL_SOCKET, syscall.SO_PEERCRED)
		if e != nil {
			sockErr = e
			return
		}
		uid = cred.Uid
	})
	if err != nil {
		return 0, err
	}
	return uid, sockErr
}

func main() {
	if len(os.Args) < 2 {
		log.Fatal("usage: od-sinks <audit-sink|owner-alert-sink> [flags]")
	}
	mode := os.Args[1]
	fs := flag.NewFlagSet(mode, flag.ExitOnError)
	socketPath := fs.String("socket", "", "unix socket path")
	dataDir := fs.String("data-dir", "", "private data directory")
	allowedUID := fs.Uint("allowed-uid", 0, "allowed peer uid (root is always allowed for verification)")
	_ = fs.Parse(os.Args[2:])
	if *socketPath == "" || *dataDir == "" || *allowedUID == 0 {
		log.Fatal("missing --socket, --data-dir, or --allowed-uid")
	}
	_ = os.MkdirAll(*dataDir, 0700)
	_ = os.Chmod(*dataDir, 0700)
	kind := "audit"
	file := filepath.Join(*dataDir, "audit.jsonl")
	if mode == "owner-alert-sink" {
		kind = "owner"
		file = filepath.Join(*dataDir, "owner_alerts.jsonl")
	} else if mode != "audit-sink" {
		log.Fatalf("unknown mode %s", mode)
	}
	st := openStore(file, kind)
	if st.loadErr != nil {
		log.Printf("INTEGRITY_CHECK_FAILED mode=%s file=%s error=%v", mode, file, st.loadErr)
	} else {
		log.Printf("store loaded mode=%s file=%s seq=%d hash=%s lines=%d", mode, file, st.seq, st.hash, st.lines)
	}
	_ = os.Remove(*socketPath)
	syscall.Umask(0007)
	ln, err := net.Listen("unix", *socketPath)
	if err != nil {
		log.Fatalf("listen %s: %v", *socketPath, err)
	}
	_ = os.Chmod(*socketPath, 0660)
	defer ln.Close()
	sig := make(chan os.Signal, 1)
	signal.Notify(sig, syscall.SIGTERM, syscall.SIGINT)
	go func() {
		<-sig
		_ = ln.Close()
		os.Exit(0)
	}()
	log.Printf("%s listening socket=%s allowed_uid=%d", mode, *socketPath, *allowedUID)
	for {
		conn, err := ln.Accept()
		if err != nil {
			return
		}
		go handleConn(conn, st, uint32(*allowedUID))
	}
}

func handleConn(conn net.Conn, st *store, allowed uint32) {
	defer conn.Close()
	uid, err := peerUID(conn)
	if err != nil || (uid != allowed && uid != 0) {
		log.Printf("peer rejected uid=%d err=%v", uid, err)
		_ = json.NewEncoder(conn).Encode(response{OK: false, Error: "peer uid not authorized"})
		return
	}
	sc := bufio.NewScanner(conn)
	sc.Buffer(make([]byte, 64*1024), 16*1024*1024)
	enc := json.NewEncoder(conn)
	for sc.Scan() {
		line := strings.TrimSpace(sc.Text())
		if line == "" {
			continue
		}
		var req request
		if err := json.Unmarshal([]byte(line), &req); err != nil {
			_ = enc.Encode(response{OK: false, Error: "invalid json"})
			continue
		}
		switch req.Op {
		case "verify":
			seq, hash, lines, dangling, err := st.verify()
			if err != nil {
				_ = enc.Encode(response{OK: false, Error: err.Error(), IntegrityOK: false})
			} else {
				_ = enc.Encode(response{OK: true, Seq: seq, Hash: hash, Lines: lines, DanglingPre: dangling, IntegrityOK: true})
			}
		case "append":
			ev := req.Event
			if st.kind == "owner" {
				ev = req.Alert
			}
			if ev == nil {
				_ = enc.Encode(response{OK: false, Error: "missing event"})
				continue
			}
			seq, hash, err := st.appendEvent(ev)
			if err != nil {
				log.Printf("append failed kind=%s error=%v", st.kind, err)
				_ = enc.Encode(response{OK: false, Error: err.Error()})
			} else {
				_ = enc.Encode(response{OK: true, Seq: seq, Hash: hash})
			}
		default:
			_ = enc.Encode(response{OK: false, Error: "unknown op"})
		}
	}
}