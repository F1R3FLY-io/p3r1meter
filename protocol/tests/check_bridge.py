"""Independent translated R02 check of the actual Dev1 DAG (not rebuilt proof).
This runs only outside native DDL. No asserted acceptance is a native result.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'adapter'))
import axiom_c_checker_r02 as ax
from prepare_r01 import cases,Checker,R,val,tag,need,typed,GEN
from dataclasses import replace
import json,re

def check(name,doc,e,candidate):
    c=Checker(doc)
    h=R(e['h'])
    B,_=c.graph(h)
    D={str(n):ax.Body(a,tuple(str(p) for p in parents),depth) for n,(a,depth,parents) in B.items()}
    scope=ax.Scope('C','C-fixture','NATIVE-PROVISION-R01',str(c.get(h,'ctx')[3]),e['target'],'genesis',0,'dev2-fixture')
    ctx=ax.Context(scope,D,{})
    def form(r):
        f=c.get(r)
        if tag(f)=='apAtom':return ('apby',str(val(f[1])))
        if tag(f)=='boxF':return ('box',form(f[1]))
        if tag(f)=='exF':return ('existsopen',form(f[1]))
        raise ValueError('outside admitted AP fragment')
    def goal(r):
        h0,p,o,s,k,f=c.g(r)
        need(h0==h,'exact context translation')
        return ax.goal(ctx,p,tuple(o),{'pos':'+','neg':'-'}[s],{'t':2,'b':1}[k],form(f))
    def path(r):return tuple(map(str,c.seq(c.get(r,'path')[4],'item')))
    def proof(r):
        x=c.get(r,'apby','one','all');g=goal(x[1])
        if tag(x)=='apby':
            p=c.get(x[3],'ap')
            rows=[]
            for ref in c.seq(p[6],'link'):
                k,_,_,z,pp=c.get(ref,'cmpL','cmpR')
                rows.append((str(val(z)),0 if k=='cmpL' else 1,path(pp)))
            # R02 canonical key order is actual strings, not arbitrary local handle order.
            a,b=str(val(p[2])),str(val(p[3]))
            need(str(val(x[2]))==a,'actual leaf author witness')
            return ax.Proof(g,'apby',('some',a,('ap+',a,b,path(p[5]),tuple(sorted(rows)))))
        if tag(x)=='all':
            return ax.Proof(g,'all',tuple(('ABCD'[k],proof(p)) for k,p in c.seq(x[2],'slot')))
        return ax.Proof(g,'one',(ax.Q[x[2]],proof(x[3])))
    # Caller claim independently fixed by the exact allocation plan, not incoming manifest.
    g=ax.goal(ctx,'B',ax.I,'+',ax.T,('existsopen',('box',('apby',str(e['anchor'])))))
    w=proof(R(e['w']))
    need(ax.check(ctx,g,w),'R02 actual translated positive W')
    claim=(tuple('BCD'),tuple(str(x['body']) for x in e['factors']),str(e['anchor']),e['target'])
    m=ax.Manifest(scope,ctx.id,*claim,w)
    good=ax.check_manifest(ctx,m,scope,claim)
    need(good == (name!='reflexive'),'R02 exact independent strict result')
    if name in ('wrong_p','wrong_O'):
        wrong=proof(R(1104));need(ax.check(ctx,wrong.goal,wrong),'actual supplied wrong outer logical W')
        need(not ax.check_manifest(ctx,replace(m,proof=wrong),scope,claim),'R02 off-index strict rejection')
    return good

count=0
for name,doc,e,c in cases():
    print(name,'R02 strict caller',check(name,doc,e,c))
    count+=1
need(count==14,'all 14 data cases')
# Exact leaf table records/body cap vs written template lengths; these are source metrics only.
for n in ('positive','reflexive'):
    data=json.loads((GEN/(n+'.json')).read_text())
    raw=data['table']['records']
    source=(GEN/(n+'.rho')).read_text()
    bodies=re.findall(r'CProofSlice:[A-Za-z]+\x60([^\x60]+)\x60',source)
    need(max(map(lambda v:len(v.encode()),bodies))<=256,'template byte cap')
    print(n,'table_records',len(raw),'record_body_bytes_sum',sum(len(v.encode()) for v in raw.values()),
          'max_record_body_bytes',max(len(v.encode()) for v in raw.values()),
          'written_templates',len(bodies),'max_written_template_bytes',max(len(v.encode()) for v in bodies),
          'rho_source_bytes',len(source.encode()),'native_filled_bytes NOT RUN')
print('14 actual DAG -> R02 checks, including genuine reflexive and two off-index W; native NOT RUN')
