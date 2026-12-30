"""Forward newline-delimited MCP requests to KitchenOwl on macOS."""
import json
import subprocess
import sys
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def main():
    endpoint, service = sys.argv[1:]
    if not endpoint.startswith("https://"):
        raise SystemExit("HTTPS required")
    token = subprocess.check_output([
        "/usr/bin/security", "find-generic-password", "-s", service, "-w"
    ], text=True).strip()
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    for line in sys.stdin.buffer:
        message = json.loads(line)
        request = urllib.request.Request(endpoint, data=line, headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "Authorization": "Bearer " + token,
        })
        try:
            with client.open(request, timeout=60) as response:
                if "id" not in message:
                    continue
                result = json.load(response)
        except (OSError, ValueError):
            if "id" not in message:
                continue
            result = {"jsonrpc": "2.0", "id": message["id"],
                      "error": {"code": -32603, "message": "KitchenOwl MCP request failed"}}
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
