"""Gets the real 3D model and pads of LCSC parts from EasyEDA, the same source as the user's lcsc-agent-finder. Sends only part numbers.
usage: python lcsc_models.py <folder> C318884 C165948 ...   -> <folder>/C318884.step and C318884.json (raw part data); files that exist are kept"""
import json, os, sys, time, urllib.request
API = 'https://easyeda.com/api/products/{}/components?version=6.4.19.5'; STEP = 'https://modules.easyeda.com/qAxj6KHrDKw4blvCG8QJPs7Y/{}'; last = {}
def get(url):
    h = url.split('/')[2]; time.sleep(max(0, last.get(h, 0) + 1.1 - time.time())); last[h] = time.time()      # at most one request a second per host
    return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'lcsc-model-fetch/1.0'}), timeout=25).read()
def node(part):                                                                                                 # the footprint's link to its 3D model
    for s in part['packageDetail']['dataStr']['shape']:
        if s.startswith('SVGNODE~'):
            a = json.loads(s[8:])['attrs']
            if a.get('uuid'): return a
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for c in sys.argv[2:]:
        try:
            j = f'{out}/{c}.json'
            if not os.path.exists(j):
                r = json.loads(get(API.format(c)))['result']; json.dump(r, open(j, 'w', encoding='utf8'))
            r = json.load(open(j, encoding='utf8')); a = node(r); f = f'{out}/{c}.step'
            if not a: print(c, r['packageDetail']['title'], 'NO MODEL'); continue
            if not os.path.exists(f):
                d = get(STEP.format(a['uuid'])); assert d[:12] == b'ISO-10303-21', d[:40]; open(f, 'wb').write(d)
            print(c, r['packageDetail']['title'], '|', a.get('title'), '|', os.path.getsize(f) // 1024, 'KB')
        except Exception as e: print(c, 'FAILED', repr(e)[:150])
