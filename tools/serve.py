#!/usr/bin/env python3
"""Preview a static gallery with byte ranges, compression and short-lived caching."""

from __future__ import annotations

import argparse
import gzip
import os
import re
import signal
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


def byte_ranges(header: str, size: int) -> list[tuple[int, int]]:
    """Return inclusive byte intervals, excluding unsatisfiable parts."""
    ranges = []
    for part in header.split("=", 1)[1].split(","):
        match = re.fullmatch(r"(\d*)-(\d*)", part.strip())
        if not match or not any(match.groups()):
            raise ValueError("Invalid byte range")
        first, last = match.groups()
        if first:
            start = int(first)
            end = min(int(last), size - 1) if last else size - 1
        else:
            start = max(0, size - int(last))
            end = size - 1
        if start <= end:
            ranges.append((start, end))
    return ranges


def accepts_gzip(header: str) -> bool:
    accepted = {}
    for part in header.lower().split(","):
        coding, _, params = part.partition(";")
        accepted[coding.strip()] = not re.search(r"\bq\s*=\s*0(?:\.0*)?\s*$", params)
    return accepted.get("gzip", accepted.get("*", False))


class PreviewHandler(SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".webp": "image/webp", ".mp4": "video/mp4",
        ".json": "application/json; charset=utf-8", ".svg": "image/svg+xml",
        ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
        **dict.fromkeys((".eps", ".eds", ".md", ".py"), "text/plain; charset=utf-8"),
    }

    def log_message(self, fmt, *args):
        if not self.server.quiet:
            super().log_message(fmt, *args)

    def handle(self):
        # Leaving a hover preview or seeking can interrupt a transfer.
        try:
            super().handle()
        except (ConnectionError, TimeoutError):
            pass

    def do_HEAD(self):
        self.serve_file(head=True)

    def do_GET(self):
        self.serve_file(head=False)

    def serve_file(self, head: bool):
        path = Path(self.translate_path(self.path))
        if path.is_dir():
            path = path / "index.html"
        if not path.resolve().is_relative_to(self.directory) or not path.is_file():
            self.send_error(404)
            return
        with path.open("rb") as source:
            stat = os.fstat(source.fileno())
            size = stat.st_size
            modified = self.date_time_string(stat.st_mtime)
            mime = self.guess_type(str(path))
            text = mime.startswith(("text/", "application/json", "image/svg+xml"))
            header = self.headers.get("Range", "")
            ranged = header.lower().startswith("bytes=") and self.headers.get("If-Range", modified) == modified
            if ranged:
                try:
                    ranges = byte_ranges(header, size)
                except ValueError:
                    ranges = []
                if not ranges:
                    self.send_response(416)
                    self.send_header("Accept-Ranges", "bytes")
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
            else:
                ranges = [(0, size - 1)]

            self.send_response(206 if ranged else 200)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Last-Modified", modified)
            self.send_header("Cache-Control", "no-cache" if text else "max-age=60")
            if text:
                self.send_header("Vary", "Accept-Encoding")

            encoded = None
            prefixes = [b""]
            ending = b""
            if len(ranges) > 1:
                boundary = os.urandom(12).hex()
                prefixes = [
                    (f"--{boundary}\r\nContent-Type: {mime}\r\n"
                     f"Content-Range: bytes {start}-{end}/{size}\r\n\r\n").encode("ascii")
                    for start, end in ranges
                ]
                for i in range(1, len(prefixes)):
                    prefixes[i] = b"\r\n" + prefixes[i]
                ending = f"\r\n--{boundary}--\r\n".encode("ascii")
                mime = f"multipart/byteranges; boundary={boundary}"
            elif ranged:
                start, end = ranges[0]
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            elif text and accepts_gzip(self.headers.get("Accept-Encoding", "")):
                encoded = gzip.compress(source.read(), compresslevel=3, mtime=0)
                self.send_header("Content-Encoding", "gzip")

            length = sum(len(p) + end - start + 1 for p, (start, end) in zip(prefixes, ranges)) + len(ending)
            self.send_header("Content-Length", str(len(encoded) if encoded else length))
            self.send_header("Content-Type", mime)
            self.end_headers()
            if head:
                return
            if encoded:
                self.wfile.write(encoded)
                return
            for prefix, (start, end) in zip(prefixes, ranges):
                self.wfile.write(prefix)
                source.seek(start)
                remaining = end - start + 1
                while remaining:
                    chunk = source.read(min(remaining, 64 * 1024))
                    if not chunk:
                        self.close_connection = True
                        return
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
            self.wfile.write(ending)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--dir", type=Path, default=Path(__file__).resolve().parents[1] / "dist")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args()
    if not args.dir.is_dir():
        parser.error("Missing site directory. Run tools/build.py first.")
    handler = partial(PreviewHandler, directory=str(args.dir.resolve()))
    with ThreadingHTTPServer((args.host, args.port), handler) as server:
        server.quiet = args.quiet
        signal.signal(signal.SIGTERM, signal.default_int_handler)
        print(f"Serving http://{args.host}:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
