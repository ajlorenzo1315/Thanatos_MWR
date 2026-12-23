import json

from datetime import datetime, timezone
from http.server import HTTPServer, BaseHTTPRequestHandler


FIXED_MESSAGE = {
    "experiment": "thanatos_network_lab",
    "event": "test_connection"
}


class LabHandler(BaseHTTPRequestHandler):

    def respond(self, status, data):

        body = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header(
            "Content-Type",
            "application/json"
        )
        self.send_header(
            "Content-Length",
            str(len(body))
        )
        self.end_headers()

        self.wfile.write(body)

    def do_GET(self):

        if self.path == "/health":

            self.respond(200, {
                "status": "online"
            })

        else:

            self.respond(404, {
                "status": "not_found"
            })

    def do_POST(self):

        if self.path != "/test":

            self.respond(404, {
                "status": "not_found"
            })

            return

        try:

            length = int(
                self.headers.get("Content-Length", "0")
            )

            if not 0 < length <= 256:

                self.respond(400, {
                    "status": "invalid_length"
                })

                return

            data = json.loads(
                self.rfile.read(length)
            )

            if data != FIXED_MESSAGE:

                self.respond(400, {
                    "status": "invalid_test_message"
                })

                return

            timestamp = datetime.now(
                timezone.utc
            ).isoformat()

            print(
                f"[THANATOS_NETWORK] "
                f"{timestamp} TEST_RECEIVED",
                flush=True
            )

            self.respond(200, {
                "status": "accepted",
                "timestamp": timestamp
            })

        except (ValueError, UnicodeError):

            self.respond(400, {
                "status": "invalid_json"
            })


if __name__ == "__main__":

    server = HTTPServer(
        ("127.0.0.1", 8080),
        LabHandler
    )

    print(
        "Laboratory server: http://127.0.0.1:8080",
        flush=True
    )

    server.serve_forever()

