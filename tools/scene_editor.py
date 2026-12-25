#!/usr/bin/env python3
"""Open the scene editor in your browser:
python tools/scene_editor.py [--library path/to/open-models] [--port 8720]

Everything stays on this computer. Scenes are saved and built into the max folder.
Without --library it looks for an open-models folder next to this one, then falls back to downloading models as you use them.
"""
import argparse, hashlib, io, json, os, struct, sys, threading, urllib.parse, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from psx_bake import Bake
from build_scene import CACHE, LANDFORMS, SHAPES, TEXTURES, textures, Library, SceneError, add_ground, add_scatter, build, check_name, names, piece, tidy, write_list, DETAIL

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json',
         '.jxs': 'text/xml; charset=utf-8', '.png': 'image/png', '.jxf': 'application/octet-stream', '.svg': 'image/svg+xml'}
baking = threading.Lock()

def version():
    h = hashlib.sha256()
    for f in ('psx_bake.py', 'psx_shapes.py', 'psx_terrain.py', 'build_scene.py'): h.update(open(os.path.join(HERE, f), 'rb').read())
    if os.path.isdir(TEXTURES):
        for f in sorted(os.listdir(TEXTURES)): h.update(('%s %d' % (f, os.stat(os.path.join(TEXTURES, f)).st_mtime_ns)).encode())
    return h.hexdigest()[:12]

def geometry(lib, spec, stamp):
    """What the converter makes of one model, or the ground with its scattered copies: vertex count, png size,
    how many of the vertices can be clicked on, 8 floats per vertex, texture page."""
    key = hashlib.sha256((stamp + json.dumps(spec, sort_keys=True)).encode()).hexdigest(); path = os.path.join(CACHE, 'pieces', key)
    if os.path.isfile(path): return open(path, 'rb').read()
    with baking:
        if 'ground' in spec:
            tidy(dict(name='preview', ground=spec['ground'], scatter=spec.get('scatter') or []))
            b = Bake(128, 512, 256); add_ground(b, spec['ground']); hit = sum(map(len, b.parts))*3
            add_scatter(b, b, lib, spec); A = np.concatenate(b.parts) if b.parts else np.zeros((0, 3, 11))
        else:
            slot = DETAIL[spec.get('detail', 'high')][1]; b = Bake(max(slot, 128), max(slot*2, 256)); A = np.concatenate(piece(b, lib, spec), -1); hit = len(A)*3
    V = A.reshape(-1, A.shape[-1])[:, :8].astype('<f4'); V[:, 4] = 1 - V[:, 4]
    im = b.page.img.convert('RGB'); im.putpixel((0, 0), (255, 0, 255)); im.putpixel((0, b.page.size - 1), (0, 255, 0)); f = io.BytesIO(); im.save(f, 'PNG'); png = f.getvalue()
    data = struct.pack('<III', len(V), len(png), hit) + V.tobytes() + png
    if 'ground' not in spec:                    # grounds are large and change often: not worth keeping on disk
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path + '.%d' % threading.get_ident(), 'wb') as f: f.write(data)
        os.replace(f.name, path)
    return data

class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'; lib = out = stamp = None
    def log_message(self, *a): pass
    def reply(self, data, kind='application/json', code=200, cache=False):
        if not isinstance(data, bytes): data = json.dumps(data).encode()
        self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'max-age=86400' if cache else 'no-store'); self.send_header('X-Content-Type-Options', 'nosniff'); self.end_headers(); self.wfile.write(data)
    def local(self):
        """Other websites must not be able to reach this server through your browser."""
        port = self.server.server_address[1]; hosts = ('127.0.0.1:%d' % port, 'localhost:%d' % port); origin = self.headers.get('Origin')
        return self.headers.get('Host') in hosts and (origin is None or origin in ['http://' + h for h in hosts])
    def answer(self, work):
        if not self.local(): self.close_connection = True; return self.reply({'error': 'Only this computer can use the editor.'}, code=403)
        try: work()
        except (BrokenPipeError, ConnectionResetError): pass
        except SceneError as e: self.reply({'error': str(e)}, code=400)
        except Exception as e:
            import traceback; traceback.print_exc(); self.reply({'error': 'Something went wrong: %s. Details are in the terminal.' % e}, code=500)
    def do_GET(self): self.answer(self.get)
    def do_POST(self): self.answer(self.post)
    def disk(self, folder, name):
        ext = os.path.splitext(name)[1]; p = os.path.join(folder, name)
        if os.path.basename(name) != name or ext not in TYPES or not os.path.isfile(p): return self.reply({'error': 'Not found: ' + name}, code=404)
        with open(p, 'rb') as f: self.reply(f.read(), TYPES[ext])
    def get(self):
        u = urllib.parse.urlsplit(self.path); q = dict(urllib.parse.parse_qsl(u.query)); path = urllib.parse.unquote(u.path); first, _, rest = path[1:].partition('/')
        if path == '/': return self.disk(os.path.join(ROOT, 'editor'), 'index.html')
        if first == 'max': return self.disk(self.out if rest.startswith('psx_') else os.path.join(ROOT, 'max'), rest)
        if first == 'template': return self.disk(os.path.join(ROOT, 'editor', 'templates'), rest)
        if first == 'thumb':
            with open(self.lib.thumb(rest), 'rb') as f: return self.reply(f.read(), 'image/webp', cache=True)
        if path == '/api/library':
            rows = [[k, r['title'], r['triangles']['after'], r['license'], bool(r.get('review'))] for k, r in self.lib.rows.items()]
            return self.reply(dict(models=rows, shapes=SHAPES, landforms=LANDFORMS, textures=textures(), local=bool(self.lib.root)))
        if path == '/api/scenes': return self.reply(dict(scenes=names(self.out), templates=sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'editor', 'templates')) if f.endswith('.json'))))
        if path == '/api/scene': return self.disk(self.out, 'psx_%s_scene.json' % check_name(q.get('name')))
        if path == '/api/piece': return self.reply(geometry(self.lib, json.loads(q.get('spec', '{}')), self.stamp), 'application/octet-stream')
        if first in ('editor.js', 'editor.css', 'icon.svg'): return self.disk(os.path.join(ROOT, 'editor'), path[1:])
        self.reply({'error': 'Not found'}, code=404)
    def post(self):
        size = int(self.headers.get('Content-Length') or 0)
        if self.headers.get('Content-Type') != 'application/json' or size > 4_000_000: self.close_connection = True; return self.reply({'error': 'Bad request'}, code=400)
        try: s = tidy(json.loads(self.rfile.read(size)))
        except ValueError as e: raise e if isinstance(e, SceneError) else SceneError('Not a scene file.')
        if self.path == '/api/save':
            with baking:
                p = os.path.join(self.out, 'psx_%s_scene.json' % s['name'])
                with open(p + '.part', 'w') as f: json.dump(s, f, indent=1)
                os.replace(p + '.part', p); write_list(self.out)
            return self.reply({'saved': s['name']})
        if self.path == '/api/build':
            with baking: return self.reply(build(s, self.lib, self.out))
        self.reply({'error': 'Not found'}, code=404)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--library'); p.add_argument('--out', default=os.path.join(ROOT, 'max')); p.add_argument('--port', type=int, default=8720); p.add_argument('--no-browser', action='store_true')
    a = p.parse_args(); near = os.path.join(os.path.dirname(ROOT), 'open-models')
    if not a.library and os.path.isfile(os.path.join(near, 'manifest.jsonl')): a.library = near
    try: Handler.lib = Library(a.library)
    except SceneError as e: sys.exit(str(e))
    Handler.out = os.path.abspath(a.out); Handler.stamp = version()
    try: server = ThreadingHTTPServer(('127.0.0.1', a.port), Handler)
    except OSError: sys.exit('Port %d is in use. The editor may already be open; otherwise add --port %d' % (a.port, a.port + 1))
    server.daemon_threads = True; url = 'http://127.0.0.1:%d/' % a.port
    print('Scene editor: %s   models: %s   (Ctrl+C to stop)' % (url, a.library or 'downloaded as you use them'), flush=True)
    if not a.no_browser: webbrowser.open(url)
    try: server.serve_forever()
    except KeyboardInterrupt: print()
