"""
Docker Service Monitor - Web 服务
提供 REST API + 前端看板
"""

import json
import os
import http.server
import socketserver
from urllib.parse import urlparse

from monitor import DockerMonitor

PORT = 8080
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
monitor = DockerMonitor()


class DashboardHandler(http.server.BaseHTTPRequestHandler):
    """HTTP 请求处理"""

    def _send_json(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def _send_html(self, content, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(content.encode())

    def _send_static(self, path):
        """发送静态文件"""
        file_path = os.path.join(STATIC_DIR, path.lstrip("/"))
        if not os.path.isfile(file_path) or ".." in path:
            self.send_response(404)
            self.end_headers()
            return

        ext_map = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css",
            ".js": "application/javascript",
            ".svg": "image/svg+xml",
            ".png": "image/png",
            ".ico": "image/x-icon",
        }
        ext = os.path.splitext(file_path)[1]
        content_type = ext_map.get(ext, "application/octet-stream")

        with open(file_path, "rb") as f:
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.end_headers()
            self.wfile.write(f.read())

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/":
            self._send_static("index.html")
        elif path == "/api/status":
            self._send_json(monitor.get_full_status())
        elif path == "/api/containers":
            self._send_json({"containers": monitor.get_containers()})
        elif path == "/api/stats":
            self._send_json({"stats": monitor.get_stats()})
        elif path == "/api/system":
            self._send_json({"system": monitor.get_system_info()})
        elif path.startswith("/static/") or path.startswith("/"):
            self._send_static(path.lstrip("/"))
        else:
            self._send_json({"error": "not found"}, 404)

    def log_message(self, format, *args):
        """静默日志"""
        print(f"[{self.log_date_time_string()}] {args[0]} {args[1]} {args[2]}")


def main():
    print(f"🐳 Docker Service Monitor")
    print(f"   启动服务: http://0.0.0.0:{PORT}")
    print(f"   API:      http://0.0.0.0:{PORT}/api/status")
    print()

    with socketserver.TCPServer(("0.0.0.0", PORT), DashboardHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n服务已停止")


if __name__ == "__main__":
    main()
