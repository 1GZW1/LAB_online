# b_listener.py - 运行在主机 B 上
from http.server import HTTPServer, BaseHTTPRequestHandler
import webbrowser
import urllib.parse

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith('/open'):
            # 解析 URL 参数
            query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            url = query.get('url', ['https://www.example.com'])[0]
            if not url.startswith('http'):
                url = 'https://' + url
            webbrowser.open(url)
            self.send_response(200)
            self.end_headers()
            self.wfile.write(f'Opened: {url}'.encode())
        else:
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'Usage: /open?url=xxx')

if __name__ == '__main__':
    server = HTTPServer(('0.0.0.0', 5001), Handler)
    print("Listening on http://0.0.0.0:5001")
    server.serve_forever()