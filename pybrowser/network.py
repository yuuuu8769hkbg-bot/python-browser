"""
Educational HTTP/HTTPS client implemented with Python sockets.
This module is independent of Qt WebEngine. WebEngine renders modern pages;
this module demonstrates DNS, TCP, TLS, HTTP requests and redirects.
"""
import socket
import ssl
from urllib.parse import urlsplit, urljoin

REDIRECT_CODES = {301, 302, 303, 307, 308}

class NetworkError(Exception):
    pass

def request(url, method="GET", body=None, headers=None, timeout=12, max_redirects=5):
    headers = dict(headers or {})
    current = url
    for _ in range(max_redirects + 1):
        parts = urlsplit(current)
        if parts.scheme not in ("http", "https") or not parts.hostname:
            raise NetworkError("Only valid HTTP/HTTPS URLs are supported.")
        port = parts.port or (443 if parts.scheme == "https" else 80)
        path = parts.path or "/"
        if parts.query:
            path += "?" + parts.query
        host_header = parts.hostname
        if parts.port:
            host_header += f":{parts.port}"
        req_headers = {
            "Host": host_header,
            "User-Agent": "PyBrowser/2.0 (Educational Socket Client)",
            "Connection": "close",
            "Accept": "*/*",
        }
        req_headers.update(headers)
        payload = body or b""
        if isinstance(payload, str):
            payload = payload.encode("utf-8")
        if payload and not any(k.lower() == "content-length" for k in req_headers):
            req_headers["Content-Length"] = str(len(payload))
        lines = [f"{method} {path} HTTP/1.1"]
        lines += [f"{k}: {v}" for k, v in req_headers.items()]
        raw = ("\r\n".join(lines) + "\r\n\r\n").encode("iso-8859-1") + payload
        try:
            with socket.create_connection((parts.hostname, port), timeout=timeout) as sock:
                if parts.scheme == "https":
                    ctx = ssl.create_default_context()
                    with ctx.wrap_socket(sock, server_hostname=parts.hostname) as secure:
                        secure.sendall(raw)
                        response = _read_all(secure)
                else:
                    sock.sendall(raw)
                    response = _read_all(sock)
        except (OSError, ssl.SSLError) as exc:
            raise NetworkError(f"Connection failed: {exc}") from exc

        head, sep, content = response.partition(b"\r\n\r\n")
        if not sep:
            raise NetworkError("Invalid HTTP response: missing header separator.")
        header_lines = head.split(b"\r\n")
        try:
            status_line = header_lines[0].decode("iso-8859-1")
            status = int(status_line.split()[1])
        except Exception as exc:
            raise NetworkError("Invalid HTTP status line.") from exc
        response_headers = {}
        for line in header_lines[1:]:
            if b":" in line:
                k, v = line.split(b":", 1)
                response_headers[k.decode("iso-8859-1").strip().lower()] = v.decode("iso-8859-1").strip()
        if status in REDIRECT_CODES and "location" in response_headers:
            current = urljoin(current, response_headers["location"])
            if status == 303 or (status in (301, 302) and method == "POST"):
                method, payload = "GET", b""
            continue
        return {
            "url": current, "status": status, "reason": status_line,
            "headers": response_headers, "body": content
        }
    raise NetworkError("Too many redirects.")

def _read_all(sock):
    chunks = []
    while True:
        data = sock.recv(65536)
        if not data:
            break
        chunks.append(data)
    return b"".join(chunks)
