#!/usr/bin/env python3
"""
AI不难用 · 视频创作台 本地静态服务（仅绑定 127.0.0.1，支持音视频 Range 拖拽播放）
"""
import http.server
import os
import re
import socketserver
import sys

HOST = "127.0.0.1"
PORT = int(os.environ.get("PORT", "4190"))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class RangeRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/health":
            body = b'{"ok":true,"app":"gpt-video-studio"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        range_header = self.headers.get("Range")
        if range_header:
            path = self.translate_path(self.path)
            if os.path.isfile(path):
                m = re.match(r"bytes=(\d+)-(\d*)", range_header.strip())
                if m:
                    file_size = os.path.getsize(path)
                    start = int(m.group(1))
                    end = int(m.group(2)) if m.group(2) else file_size - 1
                    end = min(end, file_size - 1)
                    if 0 <= start <= end < file_size:
                        length = end - start + 1
                        ctype = self.guess_type(path)
                        self.send_response(206)
                        self.send_header("Content-Type", ctype)
                        self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                        self.send_header("Content-Length", str(length))
                        self.end_headers()
                        with open(path, "rb") as f:
                            f.seek(start)
                            remaining = length
                            while remaining > 0:
                                chunk = f.read(min(65536, remaining))
                                if not chunk:
                                    break
                                self.wfile.write(chunk)
                                remaining -= len(chunk)
                        return
        super().do_GET()

    def log_message(self, format, *args):
        # 保持终端安静简洁
        pass


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    try:
        with ReusableTCPServer((HOST, PORT), RangeRequestHandler) as httpd:
            print(f"AI不难用 · 视频创作台 已启动：http://{HOST}:{PORT}/", flush=True)
            httpd.serve_forever()
    except OSError as e:
        print(f"端口 {PORT} 启动失败：{e}", file=sys.stderr)
        sys.exit(1)
