"""Exercise the real k6 script against the Lambda handler without AWS access."""

import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import ssl
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread

from src.handler import lambda_handler

HOST = "example123.execute-api.us-east-2.amazonaws.com"
TOKEN = "example-session-token"


class WorkEndpoint(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/lab/work":
            self.send_error(404)
            return

        authorization = self.headers.get("Authorization", "")
        if not (
            authorization.startswith("AWS4-HMAC-SHA256 Credential=EXAMPLEKEY/")
            and "/us-east-2/execute-api/aws4_request" in authorization
            and self.headers.get("X-Amz-Security-Token") == TOKEN
        ):
            self.send_error(403)
            return

        response = lambda_handler({}, None)
        self.send_response(response["statusCode"])
        for name, value in response["headers"].items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(response["body"].encode())


def main():
    # Keep the API Gateway URL and signing logic intact, but route only this
    # example hostname to a temporary HTTPS listener on loopback.
    with TemporaryDirectory() as directory, HTTPServer(("127.0.0.1", 0), WorkEndpoint) as server:
        certificate = Path(directory) / "local.pem"
        subprocess.run([
            "openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes",
            "-days", "1", "-subj", f"/CN={HOST}",
            "-keyout", certificate, "-out", certificate,
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(certificate)
        server.socket = context.wrap_socket(server.socket, server_side=True)

        config = Path(directory) / "k6.json"
        config.write_text(json.dumps({
            "hosts": {HOST: f"127.0.0.1:{server.server_port}"},
        }))
        env = {
            **os.environ,
            "LAB_URL": f"https://{HOST}/lab/work",
            "AWS_ACCESS_KEY_ID": "EXAMPLEKEY",
            "AWS_SECRET_ACCESS_KEY": "example-secret",
            "AWS_SESSION_TOKEN": TOKEN,
            "NO_PROXY": HOST,
        }
        thread = Thread(target=server.serve_forever)
        thread.start()
        try:
            subprocess.run([
                "k6", "run", "--config", config, "--insecure-skip-tls-verify",
                "--iterations", "1", "k6/load.js",
            ], env=env, check=True, timeout=60)
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    main()
