import re
T=re.compile(r'\s*(?:(\()|(\))|"((?:[^"\\]|\\.)*)"|([^\s()"]+))')
def parse(s):
    st=[[]];p=0;n=len(s)
    while p<n:
        m=T.match(s,p)
        if not m:break
        p=m.end()
        if m[1]:st.append([])
        elif m[2]:
            x=st.pop();st[-1].append(x)
        elif m[3] is not None:st[-1].append(m[3])
        else:st[-1].append(m[4])
    return st[0][0]
def kids(x,k):return [c for c in x if isinstance(c,list) and c and c[0]==k]
def pins(lib,name):
    syms={s[1]:s for s in kids(lib,'symbol')}
    s=syms[name];e=kids(s,'extends')
    if e:s=syms[e[0][1]]
    r=[]
    for u in kids(s,'symbol'):
        unit=int(u[1].rsplit('_',2)[1])
        for p in kids(u,'pin'):
            at=kids(p,'at')[0];r.append(dict(unit=unit,num=kids(p,'number')[0][1],name=kids(p,'name')[0][1],type=p[1],x=float(at[1]),y=float(at[2]),a=int(float(at[3]))))
    return r
