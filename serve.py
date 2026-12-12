#!/usr/bin/env python3
"""Local preview of site/ with caching off:  python3 serve.py  ->  http://localhost:8080"""
import functools, http.server, pathlib
class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()
handler = functools.partial(NoCache, directory=str(pathlib.Path(__file__).parent / 'site'))
http.server.ThreadingHTTPServer(('127.0.0.1', 8080), handler).serve_forever()
