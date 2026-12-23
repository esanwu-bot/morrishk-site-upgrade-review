package main

import (
	"crypto"
	"crypto/ecdsa"
	"crypto/elliptic"
	"crypto/rand"
	"crypto/x509"
	"crypto/x509/pkix"
	"encoding/pem"
	"flag"
	"fmt"
	"math/big"
	"net/url"
	"os"
	"path/filepath"
	"time"
)

func mustReadPEM(path string) (*pem.Block, []byte) {
	b, err := os.ReadFile(path)
	if err != nil {
		panic(err)
	}
	block, _ := pem.Decode(b)
	if block == nil {
		panic("invalid pem: " + path)
	}
	return block, b
}

func parsePrivateKey(block *pem.Block) crypto.Signer {
	if k, err := x509.ParsePKCS8PrivateKey(block.Bytes); err == nil {
		if s, ok := k.(crypto.Signer); ok {
			return s
		}
	}
	if k, err := x509.ParseECPrivateKey(block.Bytes); err == nil {
		return k
	}
	if k, err := x509.ParsePKCS1PrivateKey(block.Bytes); err == nil {
		return k
	}
	panic("unsupported private key")
}

func randomSerial() *big.Int {
	limit := new(big.Int).Lsh(big.NewInt(1), 120)
	n, err := rand.Int(rand.Reader, limit)
	if err != nil {
		panic(err)
	}
	return n
}

func issueClient(caCert *x509.Certificate, caKey crypto.Signer, cn, role string, notBefore, notAfter time.Time, outCert, outKey string) *x509.Certificate {
	key, err := ecdsa.GenerateKey(elliptic.P256(), rand.Reader)
	if err != nil {
		panic(err)
	}
	uri, _ := url.Parse("spiffe://od-q3a-04-isolated-01/role/" + role)
	tpl := &x509.Certificate{
		SerialNumber: randomSerial(),
		Subject:      pkix.Name{CommonName: cn},
		NotBefore:    notBefore,
		NotAfter:     notAfter,
		KeyUsage:     x509.KeyUsageDigitalSignature,
		ExtKeyUsage:  []x509.ExtKeyUsage{x509.ExtKeyUsageClientAuth},
		URIs:         []*url.URL{uri},
	}
	der, err := x509.CreateCertificate(rand.Reader, tpl, caCert, &key.PublicKey, caKey)
	if err != nil {
		panic(err)
	}
	cert, err := x509.ParseCertificate(der)
	if err != nil {
		panic(err)
	}
	certPEM := pem.EncodeToMemory(&pem.Block{Type: "CERTIFICATE", Bytes: der})
	keyDER, err := x509.MarshalECPrivateKey(key)
	if err != nil {
		panic(err)
	}
	keyPEM := pem.EncodeToMemory(&pem.Block{Type: "EC PRIVATE KEY", Bytes: keyDER})
	if err := os.WriteFile(outCert, certPEM, 0644); err != nil {
		panic(err)
	}
	if err := os.WriteFile(outKey, keyPEM, 0600); err != nil {
		panic(err)
	}
	return cert
}

func main() {
	mode := flag.String("mode", "", "expired|revoked|crl")
	certDir := flag.String("certs", "", "cert directory")
	outCert := flag.String("out-cert", "", "output cert path")
	outKey := flag.String("out-key", "", "output key path")
	revokedCert := flag.String("revoked-cert", "", "revoked certificate path")
	outCRL := flag.String("out-crl", "", "output CRL path")
	flag.Parse()
	if *certDir == "" || *mode == "" {
		panic("missing flags")
	}
	caBlock, _ := mustReadPEM(filepath.Join(*certDir, "ca.crt"))
	caCert, err := x509.ParseCertificate(caBlock.Bytes)
	if err != nil {
		panic(err)
	}
	keyBlock, _ := mustReadPEM(filepath.Join(*certDir, "ca.key"))
	caKey := parsePrivateKey(keyBlock)
	now := time.Now()
	switch *mode {
	case "expired":
		if *outCert == "" || *outKey == "" {
			panic("missing out-cert/out-key")
		}
		c := issueClient(caCert, caKey, "client-admin", "client-admin", now.Add(-48*time.Hour), now.Add(-24*time.Hour), *outCert, *outKey)
		fmt.Printf("expired client certificate generated serial=%s not_before=%s not_after=%s\n", c.SerialNumber.Text(16), c.NotBefore.Format(time.RFC3339), c.NotAfter.Format(time.RFC3339))
	case "revoked":
		if *outCert == "" || *outKey == "" {
			panic("missing out-cert/out-key")
		}
		c := issueClient(caCert, caKey, "client-admin", "client-admin", now.Add(-1*time.Hour), now.Add(24*time.Hour), *outCert, *outKey)
		fmt.Printf("revoked client certificate generated serial=%s not_before=%s not_after=%s\n", c.SerialNumber.Text(16), c.NotBefore.Format(time.RFC3339), c.NotAfter.Format(time.RFC3339))
	case "crl":
		if *revokedCert == "" || *outCRL == "" {
			panic("missing revoked-cert/out-crl")
		}
		rb, _ := mustReadPEM(*revokedCert)
		rc, err := x509.ParseCertificate(rb.Bytes)
		if err != nil {
			panic(err)
		}
		entries := []x509.RevocationListEntry{{
			SerialNumber:   rc.SerialNumber,
			RevocationTime: now.Add(-10 * time.Minute),
			ReasonCode:     4,
		}}
		number := randomSerial()
		tpl := &x509.RevocationList{
			Number:                    number,
			ThisUpdate:                now.Add(-1 * time.Hour),
			NextUpdate:                now.Add(7 * 24 * time.Hour),
			RevokedCertificateEntries: entries,
		}
		der, err := x509.CreateRevocationList(rand.Reader, tpl, caCert, caKey)
		if err != nil {
			panic(err)
		}
		pemBytes := pem.EncodeToMemory(&pem.Block{Type: "X509 CRL", Bytes: der})
		if err := os.WriteFile(*outCRL, pemBytes, 0644); err != nil {
			panic(err)
		}
		fmt.Printf("CRL generated number=%s revoked_serial=%s this_update=%s next_update=%s\n", number.Text(16), rc.SerialNumber.Text(16), tpl.ThisUpdate.Format(time.RFC3339), tpl.NextUpdate.Format(time.RFC3339))
	default:
		panic("unknown mode")
	}
}