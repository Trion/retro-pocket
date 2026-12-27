"""Opens the factory files again: holes, sizes, parts list against position list. python check_factory_files.py <factory folder> <pcb_mcp folder>"""
import zipfile,csv,re,sys,collections,json
sys.path.insert(0,sys.argv[2]); F=sys.argv[1]
z=zipfile.ZipFile(F+'/gerbers.zip');print('zip ok',z.testzip() is None)
for n in z.namelist():
    t=z.read(n).decode()
    if n.endswith('.drl'):
        tools=dict(re.findall(r'^T(\d+)C([\d.]+)',t,re.M));cnt=collections.Counter();cur=None
        for l in t.splitlines():
            m=re.match(r'^T(\d+)$',l)
            if m:cur=m[1]
            elif l.startswith('X') and cur:cnt[tools.get(cur)]+=1
        print(n,dict(cnt),'slots',t.count('G85')+t.count('M15'))
    elif not n.endswith('.gbrjob'):
        c=[(int(a)/1e6,int(b)/1e6) for a,b in re.findall(r'X(-?\d+)Y(-?\d+)',t)];print(n,re.findall(r'FileFunction,([^*]*)',t),len(t),'x',min(a for a,_ in c),max(a for a,_ in c),'y',min(b for _,b in c),max(b for _,b in c))
bom=[d for q in csv.DictReader(open(F+'/BOM.csv',encoding='utf8')) for d in q['Designator'].split(',')];cpl=[q['Designator'] for q in csv.DictReader(open(F+'/CPL.csv'))]
print('bom',len(bom),'cpl',len(cpl),'only bom',sorted(set(bom)-set(cpl)),'only cpl',sorted(set(cpl)-set(bom)),'double',[d for d,n in collections.Counter(bom+cpl).items() if n>2])
print(collections.Counter(q['Layer'] for q in csv.DictReader(open(F+'/CPL.csv'))))
for q in csv.DictReader(open(F+'/BOM.csv',encoding='utf8')):print(q['Designator'][:40],'|',q['Comment'],'|',q['LCSC Part #'],q['Quantity'])
