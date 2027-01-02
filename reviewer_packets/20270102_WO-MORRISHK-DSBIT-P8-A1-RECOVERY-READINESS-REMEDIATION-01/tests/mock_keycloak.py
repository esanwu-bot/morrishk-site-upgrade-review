import argparse
import json
import signal
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--port', type=int, required=True)
    ap.add_argument('--realm', default='dsbit-business-api')
    ap.add_argument('--mode', default='valid')
    args = ap.parse_args()

    base = f'http://127.0.0.1:{args.port}'
    realm = args.realm
    issuer_realm = 'dsbit-business-api-local' if args.mode == 'local' else realm
    issuer = f'{base}/realms/{issuer_realm}'

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *a):
            pass

        def _send(self, code, payload):
            body = json.dumps(payload).encode('utf-8')
            self.send_response(code)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == '/realms/master/.well-known/openid-configuration':
                self._send(200, {'issuer': f'{base}/realms/master'})
            elif self.path == f'/realms/{realm}/.well-known/openid-configuration':
                self._send(200, {
                    'issuer': issuer,
                    'token_endpoint': f'{issuer}/protocol/openid-connect/token',
                    'authorization_endpoint': f'{issuer}/protocol/openid-connect/auth',
                })
            elif self.path == f'/realms/{realm}/protocol/openid-connect/certs':
                self._send(200, {'keys': [
                    {'kty': 'RSA', 'kid': 'sig-key-1', 'use': 'sig', 'alg': 'RS256'},
                    {'kty': 'RSA', 'kid': 'enc-key-1', 'use': 'enc', 'alg': 'RSA-OAEP'},
                ]})
            elif self.path in ('/health/ready', '/health/live'):
                self._send(200, {'status': 'UP'})
            else:
                self._send(404, {'error': 'not found'})

    server = HTTPServer(('127.0.0.1', args.port), Handler)
    try:
        server.serve_forever()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    if hasattr(signal, 'SIGBREAK'):
        signal.signal(signal.SIGBREAK, lambda *_: sys.exit(0))
    main()
