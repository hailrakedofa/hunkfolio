"""Exercise the optional loopback server without using a default browser or user files."""
import importlib.util,threading,unittest,http.client
from pathlib import Path
base=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("hf_launch",base/"start.py");mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class Launcher(unittest.TestCase):
 def test_allowlist_and_distribution(self):
  with mod.ThreadingHTTPServer(("127.0.0.1",0),mod.App) as server:
   thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
   try:
    for path,status in [("/",200),("/Hunkfolio.html",200),("/README.md",404),("/../start.py",404),("/examples/",404)]:
     conn=http.client.HTTPConnection(*server.server_address,timeout=5);conn.request("GET",path);r=conn.getresponse();body=r.read();self.assertEqual(r.status,status)
     if status==200:self.assertEqual(body,(base/"Hunkfolio.html").read_bytes())
     conn.close()
   finally:server.shutdown();thread.join(3)
if __name__=="__main__":unittest.main()

