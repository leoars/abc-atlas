"""Daily aggregates only. The report runs locally over SSM."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import sqlite3
import sys

db = sqlite3.connect('counts.sqlite')
db.execute('CREATE TABLE IF NOT EXISTS counts(day TEXT, mode TEXT, event TEXT, n INTEGER, PRIMARY KEY(day, mode, event))')
events = ('view','start','finish','ios','android')
paths = {'/events/'+mode+'/'+event:(mode,event) for mode in ('demo','daily','atlas') for event in events}

class Counter(BaseHTTPRequestHandler):
    timeout = 2

    def log_message(self, *args):
        pass

    def do_POST(self):
        if (self.headers.get('Origin') != 'https://abcatlas.app' or self.path not in paths
                or self.headers.get('Content-Length','0') != '0' or 'Transfer-Encoding' in self.headers):
            return self.send_error(400)
        with db:
            db.execute('INSERT INTO counts VALUES (date("now"),?,?,1) ON CONFLICT(day,mode,event) DO UPDATE SET n=n+1',paths[self.path])
        self.send_response(204)
        self.end_headers()

if sys.argv[1:] == ['report']:
    print('Dia UTC     Página   Visitas Inícios Finais iOS Android Cliques/visitas')
    for day,mode in db.execute('SELECT DISTINCT day,mode FROM counts ORDER BY day DESC,mode'):
        totals = dict(db.execute('SELECT event,n FROM counts WHERE day=? AND mode=?',(day,mode)))
        nums = [totals.get(e,0) for e in events]
        rate = f'{sum(nums[-2:])/nums[0]:.1%}' if nums[0] else '—'
        print(day,mode.ljust(8),*(str(n).rjust(6) for n in nums),rate)
elif __name__ == '__main__':
    HTTPServer(('127.0.0.1',3600),Counter).serve_forever()
