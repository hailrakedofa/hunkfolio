"""Optional stable loopback origin (not a file or directory server). Standard library only."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import webbrowser
PORT=8764
class App(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlsplit(self.path).path not in ("/","/Hunkfolio.html"):self.send_error(404);return
        data=Path(__file__).with_name("Hunkfolio.html").read_bytes()
        self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8");self.send_header("X-Content-Type-Options","nosniff");self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
    def log_message(self,*args): pass
if __name__=="__main__":
    from sys import argv
    try:server=ThreadingHTTPServer(("127.0.0.1",PORT),App)
    except OSError:raise SystemExit("Port 8764 is busy. Close the old launcher or open Hunkfolio.html directly.")
    url=f"http://127.0.0.1:{PORT}/";print(f"Hunkfolio: {url} (Ctrl+C to close)",flush=True)
    if "--no-browser" not in argv: webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()

