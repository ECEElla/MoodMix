"""Serve only the local music library, retaining the /music/ URL prefix."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = (Path(__file__).resolve().parent / 'music').resolve()

class MusicHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        url = unquote(urlsplit(path).path)
        if not url.startswith('/music/'):
            return str(ROOT / '.not-found')
        target = (ROOT / url[len('/music/'):]).resolve()
        if not target.is_relative_to(ROOT) or target.suffix.lower() != '.mp3':
            return str(ROOT / '.not-found')
        return str(target)

if __name__ == '__main__':
    print('Serving local MP3 files on port 8000 (trusted LAN only).')
    ThreadingHTTPServer(('0.0.0.0', 8000), MusicHandler).serve_forever()
