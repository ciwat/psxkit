#!/usr/bin/env python3
"""Open the scene editor in your browser:
python tools/scene_editor.py [--library path/to/open-models] [--port 8720]

Everything stays on this computer. Scenes are saved and built into the max folder.
Without --library it looks for an open-models folder next to this one, then falls back to downloading models as you use them.
"""
import argparse, hashlib, io, json, os, struct, sys, threading, urllib.parse, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import numpy as np
from PIL import Image, ImageDraw
from psx_bake import Bake
from build_scene import CACHE, KINDS, LANDFORMS, MODELS, SHAPES, TEXTURES, textures, Library, SceneError, add_ground, add_scatter, build, check_name, names, piece, slug, tidy, write_list, DETAIL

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

def portrait(lib, key):
    """A small picture of one of your own models, made from its low-poly version."""
    r = lib.row(key); path = os.path.join(CACHE, 'pieces', hashlib.sha256(('portrait %s %d' % (r['local'], r['changed'])).encode()).hexdigest() + '.png')
    if not os.path.isfile(path):
        with baking: b = Bake(128, 256); P, T, N = piece(b, lib, dict(model=key, detail='high'))
        P = np.asarray(P, float); c = (P.reshape(-1, 3).min(0) + P.reshape(-1, 3).max(0))/2; a, e = .6, .35; R = np.array([[np.cos(a), 0, -np.sin(a)], [-np.sin(a)*np.sin(e), np.cos(e), -np.cos(a)*np.sin(e)], [np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)]])
        Q = (P - c) @ R.T; page = np.asarray(b.page.img.convert('RGB'), float); u = np.clip((T.mean(1)*b.page.size).astype(int), 0, b.page.size - 1); n = np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        shade = .45 + .6*np.abs(n @ np.array([.35, .6, .72])); col = np.clip(page[u[:, 1], u[:, 0]]*shade[:, None], 0, 255).astype(int); im = Image.new('RGB', (360, 360), (238, 238, 236)); d = ImageDraw.Draw(im); s = 165/max(np.abs(Q[..., :2]).max(), 1e-9)
        for i in np.argsort(Q[..., 2].mean(1)): d.polygon([(180 + x*s, 180 - y*s) for x, y, _ in Q[i]], fill=tuple(col[i]))
        os.makedirs(os.path.dirname(path), exist_ok=True); im.resize((180, 180), Image.LANCZOS).save(path + '.part', 'PNG'); os.replace(path + '.part', path)
    with open(path, 'rb') as f: return f.read()

def geometry(lib, spec, stamp):
    """What the converter makes of one model, or the ground with its scattered copies: vertex count, png size,
    how many of the vertices can be clicked on, 8 floats per vertex, texture page."""
    mine = [m for m in [spec.get('model')] + [m for r in spec.get('scatter') or [] if isinstance(r, dict) for m in (r.get('models') or [r.get('model')])] if isinstance(m, str) and m.startswith('mine/')]
    stamp += ''.join(str(lib.row(m)['changed']) for m in mine); key = hashlib.sha256((stamp + json.dumps(spec, sort_keys=True)).encode()).hexdigest(); path = os.path.join(CACHE, 'pieces', key)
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
            if rest.startswith('mine/'): return self.reply(portrait(self.lib, rest), 'image/png')
            with open(self.lib.thumb(rest), 'rb') as f: return self.reply(f.read(), 'image/webp', cache=True)
        if path == '/api/library':
            self.lib.rescan()
            rows = [[k, r['title'], r['triangles']['after'], r['license'], bool(r.get('review'))] for k, r in self.lib.rows.items()]
            return self.reply(dict(models=rows, shapes=SHAPES, landforms=LANDFORMS, textures=textures(), local=bool(self.lib.root)))
        if path == '/api/scenes': return self.reply(dict(scenes=names(self.out), templates=sorted(f[:-5] for f in os.listdir(os.path.join(ROOT, 'editor', 'templates')) if f.endswith('.json'))))
        if path == '/api/scene': return self.disk(self.out, 'psx_%s_scene.json' % check_name(q.get('name')))
        if path == '/api/piece': return self.reply(geometry(self.lib, json.loads(q.get('spec', '{}')), self.stamp), 'application/octet-stream')
        if first in ('editor.js', 'editor.css', 'icon.svg'): return self.disk(os.path.join(ROOT, 'editor'), path[1:])
        self.reply({'error': 'Not found'}, code=404)
    def post(self):
        size = int(self.headers.get('Content-Length') or 0); u = urllib.parse.urlsplit(self.path)
        if u.path == '/api/model':                                  # a file dropped on the window
            self.close_connection = True; stem, ext = os.path.splitext(dict(urllib.parse.parse_qsl(u.query)).get('name', '')); ext = ext.lower()
            if self.headers.get('Content-Type') != 'application/octet-stream' or not 0 < size <= 1_000_000_000: raise SceneError('That file is empty or larger than 1 GB.')
            if ext not in KINDS: raise SceneError('Use a .glb, .stl, .obj or .ply file.')
            os.makedirs(MODELS, exist_ok=True); name = slug(stem); k = 2;
            while any(os.path.exists(os.path.join(MODELS, name + e)) for e in KINDS): name = '%s-%d' % (slug(stem), k); k += 1
            path = os.path.join(MODELS, name + ext)
            try:
                with open(path + '.part', 'wb') as f:
                    while size:
                        d = self.rfile.read(min(size, 1 << 20))
                        if not d: raise SceneError('The file did not arrive whole.')
                        f.write(d); size -= len(d)
                os.replace(path + '.part', path)
            finally:
                if os.path.exists(path + '.part'): os.remove(path + '.part')
            self.lib.rescan(); return self.reply({'added': 'mine/' + name})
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
