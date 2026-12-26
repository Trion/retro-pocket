import json,sys,collections
d=json.load(open(sys.argv[1],encoding='utf8'));c=collections.Counter((v['severity'],v['type']) for v in d['violations']);print(dict(c),'unconnected',len(d['unconnected_items']))
skip=set(sys.argv[2:])
n=collections.Counter()
for v in d['violations']+[dict(u) for u in d['unconnected_items']]:
    if v['type'] in skip or n[v['type']]>=12:continue
    n[v['type']]+=1
    print(v['type'],'|',v['description'][-70:],'|',' ## '.join(i['description'][:60]+' @%.2f,%.2f'%(i['pos']['x'],i['pos']['y']) for i in v['items']))
