"""Private studio. Python 3.10+, standard library only."""
import base64, io, json, re, webbrowser, zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler, Request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIGIN = 'http://127.0.0.1:8765'
FILES = {'/director.js': HERE/'director.js', '/': HERE/'index.html', '/app.js': HERE/'app.js', '/style.css': HERE/'style.css',
         '/logo.jpeg': ROOT/'01_Brand_Identity/Mandatory_Logo.jpeg'}
VOICES = {}
for folder in (ROOT/'02_Characters').iterdir():
    if folder.is_dir() and (folder/f'{folder.name}_Character_Bible.md').exists():
        VOICES[folder.name] = (folder/f'{folder.name}_Character_Bible.md').read_text(encoding='utf8').split('## 2.')[0]
        FILES['/'+folder.name] = next(folder.glob('Meet_*'))

def library():
    result = []
    for folder in ('01_Picture_Posts','02_Reels'):
        source = (ROOT/'06_Content_Bank'/folder/'README.md').read_text(encoding='utf8')
        for block in re.split(r'(?m)^### ',source)[1:]:
            lines = [s.strip() for s in block.splitlines() if s.strip() and not s.startswith('## ')]
            key, header, *body = lines
            title, cast, mood = header.replace('**','').split(' · ')
            pose = ''
            if folder == '02_Reels':
                fmt = 'Reel'
                parts = [re.sub(r'^- \*\*\w+\*\* ', '', s) for s in body]
            elif body[0].startswith('*'):
                fmt = 'Picture'
                pose = body[0].strip('*')
                parts = [s.strip('*') for s in body[1:]]
            else:
                fmt = 'Carousel'
                parts = [re.sub(r'^\d+\. ', '',s) for s in body]
            if cast not in VOICES or not parts or any(not p for p in parts):
                raise ValueError(key)
            result.append(dict(id=key,title=title,cast=cast,mood=mood,fmt=fmt,pose=pose,parts=parts))
    if len({x['id'] for x in result}) != len(result):
        raise ValueError('Repeated idea ID')
    return sorted(result,key=lambda x:x['id'])

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None

def generate(prompt):
    if not isinstance(prompt,str) or len(prompt)>12000:
        raise ValueError()
    data = json.dumps(dict(model='qwen2.5:3b',prompt=prompt,stream=False,format='json',
                           options=dict(temperature=.85,num_predict=500))).encode()
    req = Request('http://127.0.0.1:11434/api/generate',data,{'Content-Type':'application/json'})
    with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=150) as reply:
        return json.load(reply)['response'].encode()

def package(data):
    out = io.BytesIO()
    if len(data['images'])>8:
        raise ValueError()
    with zipfile.ZipFile(out,'w') as z:
        z.writestr('caption.txt',data['caption'].encode())
        z.writestr('brief.txt',data['brief'].encode())
        for i,encoded in enumerate(data['images'],1):
            png = base64.b64decode(encoded,validate=True)
            if not png.startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError()
            z.writestr(f'{i:02}.png',png)
    return out.getvalue()

class Handler(BaseHTTPRequestHandler):
    def send(self,body,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Content-Security-Policy',"default-src 'self'; img-src 'self' data: blob:; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get('Host') != ORIGIN[7:]:
            return self.send_error(403)
        if self.path=='/library':
            return self.send(json.dumps(dict(ideas=library(),voices=VOICES)).encode(),'application/json')
        path=FILES.get(self.path)
        if not path:
            return self.send_error(404)
        import mimetypes
        self.send(path.read_bytes(),mimetypes.guess_type(path.name)[0] or 'application/octet-stream')

    def do_POST(self):
        if self.headers.get('Origin')!=ORIGIN or self.headers.get('Host')!=ORIGIN[7:]:
            return self.send_error(403)
        try:
            n=int(self.headers.get('Content-Length',0))
            if not 0<n<32000000:
                return self.send_error(413)
            data=json.loads(self.rfile.read(n))
            if self.path=='/generate':
                return self.send(generate(data['prompt']),'application/json')
            if self.path=='/pack':
                return self.send(package(data),'application/zip')
            self.send_error(404)
        except Exception:
            self.send_error(422)

if __name__=='__main__':
    print(len(library()),'ideas loaded.',ORIGIN)
    with ThreadingHTTPServer(('127.0.0.1',8765),Handler) as server:
        webbrowser.open(ORIGIN)
        server.serve_forever()
