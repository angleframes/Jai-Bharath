"""Import the two content PDFs into structured JSON. usage: parse.py <pdfdir> <out.json>"""
import pymupdf,sys,json,re,collections
base,out=sys.argv[1:3]
def lines(pdf):
    d=pymupdf.open(pdf)
    for pn,p in enumerate(d):
        L=[]
        for b in p.get_text('dict')['blocks']:
            for l in b.get('lines',[]):
                sp=[s for s in l['spans'] if s['text']]
                if not sp or not ''.join(s['text'] for s in sp).strip(): continue
                m=max(sp,key=lambda s:len(s['text'].strip()))
                if m['size']<8: continue
                L.append(dict(x=l['bbox'][0],y=l['bbox'][1],y1=l['bbox'][3],size=round(m['size'],1),serif='Serif' in m['font'],black=m['color']==0,
                    runs=[(s['text'],'Semib' in s['font']) for s in sp],page=pn+1))
        # merge pieces on the same baseline outside tables
        L.sort(key=lambda a:(round(a['y1']),a['x']))
        M=[]
        for a in L:
            if M and a['size']>=12 and M[-1]['size']>=12 and abs(M[-1]['y1']-a['y1'])<4: M[-1]['runs']+=a['runs']; continue
            M.append(a)
        prev=None
        for a in M:
            a['first']=prev is None; a['gap']=0 if prev is None else a['y1']-prev; prev=a['y1']; yield a
def txt(a): return ''.join(r[0] for r in a['runs'])
def join(s,t):
    s=s.rstrip()
    if not s: return t
    if re.search(r'\w-$',s) and t[:1].isalpha(): return s+t     # hyphen kept: all compounds in the source (verified below)
    return s+' '+t.lstrip()
def addruns(dst,runs):
    for i,(t,b) in enumerate(runs):
        if dst and dst[-1][1]==b:
            dst[-1][0]= join(dst[-1][0],t) if i==0 else dst[-1][0]+t
        else:
            if i==0 and dst and not dst[-1][0].endswith((' ','-')): dst[-1][0]+=' '
            dst.append([t,b])
def parse(pdf,src):
    pages=[];pg=None;sec=None;cur=None;docs=[]
    tab=None; cont=None
    lastkind=None
    def newsec(h): 
        nonlocal sec; sec=dict(h=h,blocks=[]); pg['sections'].append(sec)
    for a in lines(pdf):
        t=txt(a).strip()
        if a['size']>20: 
            if lastkind=='doc': docs[-1]['t']=join(docs[-1]['t'],t)
            else: docs.append(dict(t=t,intro=''))
            pg=None; lastkind='doc'; tab=None; continue
        if a['serif'] and a['size']>15:
            if lastkind=='page': pg['name']=join(pg['name'],t)
            else:
                pg=dict(src=src,doc=len(docs),name=t,page=a['page'],sections=[]); pages.append(pg); sec=None
            lastkind='page'; tab=None; continue
        if pg is None: docs[-1]['intro']=join(docs[-1]['intro'],t); lastkind='intro'; continue
        if a['serif']:
            if lastkind=='h' and a['gap']<21 and not a['first']: sec['h']=join(sec['h'],t)
            else: newsec(t)
            lastkind='h'; tab=None; continue
        if sec is None: newsec('')
        if a['size']<11.8:   # table cell
            a2=dict(x=a['x'],y=a['y'],y1=a['y1'],t=t,black=a['black'],page=a['page'])
            if tab is None:
                tab=dict(k='table',cells=[]); sec['blocks'].append(tab)
            tab['cells'].append(a2); lastkind='table'; continue
        tab=None
        m=re.match(r'^(•|\d+\.)\s*',t)
        islist=m and (a['x']>48)
        if islist:
            k='ul' if m.group(1)=='•' else 'ol'
            runs=[list(r) for r in a['runs']]
            n=len(m.group(0)); lead=''.join(r[0] for r in runs); 
            n=lead.index(m.group(1))+len(m.group(1))
            while runs and n>=len(runs[0][0]): n-=len(runs[0][0]); runs.pop(0)
            if runs: runs[0][0]=runs[0][0][n:].lstrip()
            while runs and not runs[0][0].strip(): runs.pop(0)
            if runs: runs[0][0]=runs[0][0].lstrip()
            num=None if k=='ul' else int(m.group(1)[:-1])
            bl=sec['blocks'][-1] if sec['blocks'] else None
            if bl and bl['k']==k and (k=='ul' or num==len(bl['items'])+1): bl['items'].append(runs)
            else: bl=dict(k=k,items=[runs]); sec['blocks'].append(bl)
            cur=runs; lastkind='li'; continue
        if lastkind=='li' and a['x']>=60: addruns(cur,a['runs']); continue
        # paragraph
        if a['first']:
            prevt=''.join(r[0] for r in cur).rstrip() if cur and lastkind=='p' else ''
            newp = lastkind!='p' or (a['runs'][0][1] and not (cur and cur[-1][1])) or prevt.endswith(('.','?','!',':')) 
            # a paragraph that ends mid page break with a full stop is ambiguous: use line width
            if lastkind=='p' and newp and not a['runs'][0][1] and lastw>505: newp=False
        else: newp = lastkind!='p' or a['gap']>20.5
        if newp:
            cur=[list(r) for r in a['runs']]; sec['blocks'].append(dict(k='p',runs=cur))
        else: addruns(cur,a['runs'])
        lastkind='p'; lastw=len(t)*6.2
    return pages,docs
def rows(tb):
    c=tb.pop('cells'); hdr=[x for x in c if x['black']]
    fy=(hdr[0]['page'],round(hdr[0]['y'])) ; H=[x for x in hdr if (x['page'],round(x['y']))==fy]
    xs=[x['x'] for x in H]; 
    def col(x): return min(range(len(xs)),key=lambda i:abs(xs[i]-x['x']))
    hs=['']*len(xs)
    for x in hdr:
        if x['page']==fy[0] and x['y']-hdr[0]['y']<60 : hs[col(x)]=join(hs[col(x)],x['t'])
    body=[x for x in c if not x['black']]
    body.sort(key=lambda x:(x['page'],round(x['y1']/3),x['x'])); body.sort(key=lambda x:(x['page'],x['y']))
    R=[];last={}
    prevy=None;prevp=None
    # row start = a line in column 0 (or any column) with a gap >20 to every previous line
    for x in body:
        k=col(x)
        if prevp!=x['page']:
            new = True; pb=prevp is not None
        else: new = x['y']-prevy>20.5; pb=False
        if new:
            R.append(['']*len(xs)); R[-1]=['']*len(xs); tb.setdefault('pb',[]).append(len(R)-1) if pb else None
        R[-1][k]=join(R[-1][k],x['t']); prevy=x['y'] if new or x['y']>prevy else prevy; prevp=x['page']
    for r_i in list(tb.pop('pb',[])):    # row continued over a page break
        pass
    # merge rows with an empty first cell into the row above
    O=[]
    for r in R:
        if O and not r[0]:
            O[-1]=[join(p,q) if q else p for p,q in zip(O[-1],r)]
        else: O.append(r)
    tb['head']=hs; tb['rows']=O
allp=[]; D=[]
for n,s in (('pages','site'),('courses','course')):
    P,d=parse(f'{base}/{n}.pdf',s); D+=d
    for p in P:
        for s_ in p['sections']:
            for b in s_['blocks']:
                if b['k']=='table': rows(b)
        allp.append(p)
json.dump(dict(pages=allp,docs=D),open(out,'w'),ensure_ascii=False,indent=1)
print(len(allp),'pages; docs',[x['t'] for x in D])
