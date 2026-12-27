"""Bounded same-session readyB/proof diagnostics (NOT schedule s020..s022).

Uses exact Dev2 R03 checked-attempt source and exact Dev1 fixed projection.
A separate lab grant triggers the actual native same-lexical-scope consumer.
An intentional wrong private seal is a rejection test, not a resource refusal.
No PROOF_OK / work- or slot-authority normalization is inferred by Python.
"""
import json
from pathlib import Path
import sys
from adapter import Adapter, data, get_row, raw_comm, raw_produce, one, need, git, sha

APP=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(APP/'protocol/adapter'))
import prepare_r03 as r03
import prepare as p

def q(x):return json.dumps(x,separators=(',',':'))
FIELDS=['profile','domain','tableId','context','targetId','prior','gen','stageId','scan','anchorId','provedB','provedC','provedD','snapshot']
KINDS=('guard','product-completed','observation','discharged','retained','diagnostic','retirement','terminal')
# Read-only descriptor attribution; never grant or inject into these names.
# Native rule 5 forbids typed name extrusion: never pass leaf/machine/slot/
# All/One/Manifest channels as values. Never disclose the private proof seal.
# Attribute typed joins by the ordinary companion channels and the actual
# raw receive/arity; the remaining typed channel hashes stay opaque.
ATTEMPT_CHANNELS=('inB','inC','inD','checkedInput','registry','product','permit','finalPermit')

def native_binding(body,plan,prefix,mode):
    """Append actual receiver within Dev3's private readyB lexical root."""
    need(body.endswith('\n}\n'),"exact streaming source boundary")
    first=prefix+'B.scan19.check0'
    retry=prefix+'B.scan19.retry1'
    job=p.logical_job(plan)
    act0=p.scope(plan,first); act1=p.scope(plan,retry)
    def emit(name,expr):return '@'+q(prefix+name)+'!('+expr+')'
    def literal(name,values):return emit(name,q(values))
    def attempt(inv,physical,case,payer):
        src=p.attempt(plan,case,inv,body_expressions=['provedB','provedC','provedD'],
                      reject_retry=(case=='forged-after-registration'))
        # Same checked native rule, explicit existing named-payer syntax.
        old='m matches (<||> <||> <||> <||> CProofSlice:NMachine`done(h0,B0,BCD,B1,C1,D1)`)'
        need(src.count(old)==1,"single native generated guard")
        src=src.replace(old,'{% '+old+' %}['+payer+']')
        marker='manifestTerm : CProofSlice in {\n'
        need(src.count(marker)==1,'exact attempt lexical scope')
        descriptors=' |\n  '.join('@'+q(prefix+'cap/'+physical+'/'+n)+'!(*'+n+')' for n in ATTEMPT_CHANNELS)
        src=src.replace(marker,marker+'  '+descriptors+' |\n',1)
        return src.replace(p.PREFIX,prefix+physical+'/')
    fields=','.join('@'+x for x in FIELDS)
    domain=plan['shared']['scope']['domain']
    conditions=f'profile == "C" and domain == {q(domain)} and tableId == {q(p.TABLE)} and context == 84 and targetId == 0 and prior == "genesis" and gen == 0 and stageId == 0 and scan == 19 and anchorId == 0 and provedB == 10 and provedC == 11 and provedD == 12 and snapshot == [0,1,2,10,11,12]'
    consumed=emit('snapshot-consumed','['+','.join(FIELDS+[q(act0),q(first),q(p.THEORY_ID)])+']')
    case='forged-after-registration' if mode=='retry' else 'positive'
    src0=attempt(first,'first',case,'payer0')
    retry_worker=''
    if mode=='retry':
        src1=attempt(retry,'retry','positive','payer1')
        retry_worker=f''' |
          for (@retained,@retiredScope,@retiredInv,@reason <- retrySignal &
               @required <- needed & @retryGrant <- @{q(prefix+'retry-grant')}) {{
            if (retryGrant == true and retained == {q(job)} and required == retained and retiredScope == {q(act0)} and retiredInv == {q(first)} and reason == "Rejected") {{
              needed!(required) |
              {emit('retry-dispatched','[required,retiredScope,retiredInv,'+q(retry)+']')} |
              {literal('retry/attempt-start',[job,act1,retry])} |
              {src1}
            }} else {{ needed!(required) | {emit('retry-rejected','[retained,retiredScope,retiredInv,reason]')} }}
          }}'''
    # Descriptor names are separate native private capabilities. They expose
    # reads in the isolated harness only (not a production actor interface).
    descriptors=' |\n'.join('@'+q(prefix+'cap/'+n)+'!(*'+n+')' for n in
                            ('needed','retrySignal','payer0','payer1'))
    worker=f'''  new needed,retrySignal,payer0,payer1 in {{
      {descriptors} |
      for ({fields} <- readyB & @grant <- @{q(prefix+'check-grant')}) {{
        if (grant == true and {conditions}) {{
          {consumed} |
          needed!({q(job)}) |
          {literal('first/attempt-start',[job,act0,first])} |
          {src0}{retry_worker}
        }} else {{ {emit('snapshot-rejected','[profile,domain,tableId,context,scan]')} }}
      }}
    }}'''
    if mode=='wrong-context':
        mark='readyB!("C",'+q(domain)+','+q(p.TABLE)+',84,0,"genesis",0,0,19,'
        need(body.count(mark)==1,"one actual complete readyB producer")
        body=body.replace(mark,mark.replace(',84,0,',',128,0,'),1)
    return body[:-3]+' |\n'+worker+'\n}\n',dict(job=job,first=first,retry=retry,scope0=act0,scope1=act1)

class HandoffAdapter(Adapter):
    def hello(self,r):
        res=super().hello(r)
        for rel in ('scenarios/native-adapter/handoff.py','protocol/adapter/prepare_r03.py',
                    'protocol/adapter/prepare.py','adapters/dev1/bridge.py'):
            f=self.args.assembly/rel
            need(sha(f)==sha(APP/rel),'exact tracked proof source '+rel)
            git(self.args.assembly,'ls-files','--error-unmatch',rel)
        self.plan=r03.load_plan(self.args.assembly)
        self.proof_prefix='p3r1meter/r04/handoff/'+self.run+'/'
        self.mode=self.args.handoff_mode;self.lab_steps=0
        res.update(qualification="bounded same-session private readyB diagnostic; not scheduled transient refusal or full observer acceptance",handoff_mode=self.mode)
        return res
    def extend_start(self,body):
        theory=(self.args.assembly/'theories/CProofSlice.theory').read_bytes()
        need(sha(self.args.assembly/'theories/CProofSlice.theory')==p.THEORY_SHA,'exact theory source')
        ch=self.proof_prefix+'install'
        source=f'new install(`rho:f1r3lang:theory:install`), ack in {{ install!("CProofSlice", "{theory.hex()}".hexToBytes(), *ack) | for (@r <- ack) {{ @{q(ch)}!(r) }} }}'
        reads=[{"name":"install","public":ch,"install":True}]
        installed=self.native.eval(source,reads)
        actual=one(data(installed['rows'],'install'),'installation response')
        need(actual['payload']==[{"accepted":p.THEORY_ID}],'actual theory installation rejected')
        raw_produce(installed,actual)
        self.install=actual
        body,self.binding=native_binding(body,self.plan,self.proof_prefix,self.mode)
        # Only the named diagnostic wallet descriptors are used for wallet queries.
        self.reads+=reads+[{"name":"proof/"+n,"capability":self.proof_prefix+"cap/"+n,
                           "wallet":n in ('payer0','payer1')} for n in ('needed','retrySignal','payer0','payer1')]
        keys=['snapshot-consumed','snapshot-rejected','retry-dispatched','retry-rejected','check-grant','retry-grant']
        keys += [physical+'/'+k for physical in ('first','retry') for k in ('attempt-start',)+KINDS]
        self.reads += [{"name":"proof/"+k,"public":self.proof_prefix+k} for k in keys]
        self.reads += [{"name":"proof/"+physical+"/cap/"+n,"capability":self.proof_prefix+"cap/"+physical+"/"+n,
                       "optional":True,"descriptor_only":True}
                       for physical in ('first','retry') for n in ATTEMPT_CHANNELS]
        self.keys=keys
        return body
    def proof_data(self,rows,key):return data(rows,'proof/'+key)
    def exactly(self,rows,key,expected):
        d=one(self.proof_data(rows,key),key)
        need(d['payload']==[expected],'actual payload mismatch '+key)
        return d
    def no(self,rows,*keys):
        need(all(not self.proof_data(rows,k) for k in keys),'unexpected actual proof output '+str(keys))
    def lab(self,r):
        need(self.started and r['run_id']==self.run,'lab lifecycle')
        op=r['op']; mode=self.mode; b=self.binding
        need(set(r)=={'op','request_id','run_id'},'lab grants accept no graph or outcome payload')
        limit=18 if mode=='delayed' else 20
        need(self.step==limit,'lab proof control requires actual captured prefix')
        if op=='lab.handoff':need(self.lab_steps==0,'first grant only');key='check-grant'
        elif op=='lab.retry':need(mode=='retry' and self.lab_steps==1,'retry requires actual earlier rejection');key='retry-grant'
        elif op=='lab.duplicate':
            need((mode=='direct' and self.lab_steps==1) or (mode=='retry' and self.lab_steps==2),'duplicate requires earlier successful terminal')
            key='retry-grant' if mode=='retry' else 'check-grant'
        else:raise ValueError('unsupported lab op')
        prev=self.prev;prior_ready=data(prev,'readyB')
        prior_work=self.proof_data(prev,'needed');prior_signal=self.proof_data(prev,'retrySignal')
        res=self.native.eval('@'+q(self.proof_prefix+key)+'!(true)',self.reads);rows=res['rows']
        # No graph state or pending queue modification during proof service.
        for n in self.private:
            if n!='readyB':need(data(rows,n)==data(prev,n),'proof service modified unrelated graph state or pending queue')
        grantrow=get_row(rows,'proof/'+key)
        grant=one([e for e in res['events'] if e['kind']=='produce' and e['channel_hash']==grantrow['channel_hash']],'lab grant Produce')
        current={}
        for k in self.keys:
            old={d['producer_hash'] for d in self.proof_data(prev,k)}
            additions=[d for d in self.proof_data(rows,k) if d['producer_hash'] not in old]
            if additions:current[k]=[dict(datum=d,produce=raw_produce(res,d)) for d in additions]
        guards=[g for e in res['events'] if e['kind']!='comm' for g in e.get('guards',[])]
        correlation={"grant_produce":grant}
        if op=='lab.handoff' and mode=='delayed':
            need(not prior_ready and not data(rows,'readyB'),'delayed control unexpectedly ready')
            need(len(grantrow['data'])==1,'delayed grant should remain pending')
            need(not guards and not any(k!='check-grant' for k in current),'delayed produced proof')
            verdict='PENDING_NO_READY'
        elif op=='lab.handoff':
            ready=one(prior_ready,'actual prior private readyB')
            c=raw_comm(res,ready);need(c['index']==raw_comm(res,grant)['index'],'ready and actual grant not consumed together')
            need(not data(rows,'readyB') and not grantrow['data'],'ready/grant not consumed')
            correlation.update(ready=ready,ready_grant_comm=c)
            if mode=='wrong-context':
                need(ready['payload'][3]==128,'wrong context must be actual producer data')
                d=self.exactly(rows,'snapshot-rejected',['C',self.shared['scope']['domain'],p.TABLE,128,19])
                need(not guards and not self.proof_data(rows,'needed'),'wrong context established work or guard')
                self.no(rows,'snapshot-consumed',*['first/'+k for k in KINDS])
                verdict='REJECTED_WRONG_CONTEXT'
            else:
                need(ready['payload'][3]==84,'unexpected actual context')
                self.exactly(rows,'snapshot-consumed',ready['payload']+[b['scope0'],b['first'],p.THEORY_ID])
                self.exactly(rows,'first/attempt-start',[b['job'],b['scope0'],b['first']])
                if mode=='named-starved':
                    need(any(g['starved'] for g in guards),'expected actual named guard starvation absent')
                    self.no(rows,'first/guard','first/product-completed','first/observation','first/discharged')
                    need(len(self.proof_data(rows,'needed'))==1 and self.proof_data(rows,'needed')[0]['payload']==[b['job']],'required work not pending')
                    verdict='NAMED_GUARD_STARVED_PENDING_NOT_REFUSAL'
                else:
                    need(len(guards)==1 and guards[0]['phlo']>0 and not guards[0]['starved'],'missing actual paid guard')
                    self.exactly(rows,'first/guard',[b['scope0'],b['first'],'checked','h0','B0','BCD','B1','C1','D1'])
                    self.exactly(rows,'first/product-completed',[b['scope0'],b['first'],'All','BCD',133,201])
                    if mode=='retry':
                        self.exactly(rows,'first/retained',[b['job'],b['scope0'],b['first'],'Rejected'])
                        self.exactly(rows,'first/diagnostic',[b['scope0'],b['first'],'product-rejected'])
                        work=one(self.proof_data(rows,'needed'),'actual retained logical work')
                        signal=one(self.proof_data(rows,'retrySignal'),'actual private retry signal')
                        need(work['payload']==[b['job']] and signal['payload']==[b['job'],b['scope0'],b['first'],'Rejected'],'actual retained scope mismatch')
                        correlation.update(retained_work=work,work_produce=raw_produce(res,work),retry_signal=signal,signal_produce=raw_produce(res,signal))
                        self.no(rows,'first/observation','first/discharged')
                        verdict='REJECTED_WRONG_SEAL_RETAINED'
                    else:
                        self.success(rows,'first',b['scope0'],b['first'])
                        verdict='CHECKED_NATIVE_DISCHARGE'
        elif op=='lab.retry':
            work=one(prior_work,'prior actual retained work');signal=one(prior_signal,'prior native reject signal')
            c=raw_comm(res,work)
            need(c['index']==raw_comm(res,signal)['index']==raw_comm(res,grant)['index'],'retry did not consume exact retained job, signal and grant')
            correlation.update(prior_work=work,prior_signal=signal,retry_comm=c)
            self.exactly(rows,'retry-dispatched',[b['job'],b['scope0'],b['first'],b['retry']])
            self.exactly(rows,'retry/attempt-start',[b['job'],b['scope1'],b['retry']])
            need(len(guards)==1 and guards[0]['phlo']>0 and not guards[0]['starved'],'missing fresh paid guard')
            self.exactly(rows,'retry/guard',[b['scope1'],b['retry'],'checked','h0','B0','BCD','B1','C1','D1'])
            self.exactly(rows,'retry/product-completed',[b['scope1'],b['retry'],'All','BCD',133,201])
            self.success(rows,'retry',b['scope1'],b['retry'])
            self.no(rows,'first/observation','first/discharged')
            verdict='CHECKED_FRESH_RETRY_DISCHARGE'
        else:
            need(not guards and not any(k!=key for k in current),'duplicate grant created additional proof output')
            need(len(grantrow['data'])==1,'duplicate grant did not remain pending')
            need(not self.proof_data(rows,'needed') and not self.proof_data(rows,'retrySignal'),'duplicate restored completed work')
            verdict='DUPLICATE_GRANT_INERT'
        if verdict in ('CHECKED_NATIVE_DISCHARGE','CHECKED_FRESH_RETRY_DISCHARGE','REJECTED_WRONG_SEAL_RETAINED','NAMED_GUARD_STARVED_PENDING_NOT_REFUSAL'):
            physical='retry' if op=='lab.retry' else 'first'
            correlation['typed_attempt']=self.attribution(res,rows,physical,verdict,guards)
        self.prev=rows;self.lab_steps+=1
        summary=dict(verdict=verdict,execution=res['execution'],pre_root=res['pre_root'],root=res['post_root'],guard_charges=guards,
                     native_cost=res['cost']+res['ledger_booked'],new_actual_observations=current,correlation=correlation,
                     binding=self.binding,payer0=get_row(rows,'proof/payer0'),payer1=get_row(rows,'proof/payer1'),
                     replay=res['replay'])
        return {"events":[],"lab_result":summary}
    def attribution(self,res,rows,physical,verdict,guards):
        caps={n:get_row(rows,'proof/'+physical+'/cap/'+n) for n in ATTEMPT_CHANNELS}
        hashes={n:x['channel_hash'] for n,x in caps.items()}
        need(all(hashes.values()) and len(set(hashes.values()))==len(hashes),'actual attempt private names not distinct')
        desc_sources={}
        for n,row in caps.items():
            d=row['descriptor']; h=d['producer_hash']
            found=one([e for e in res['events'] if e['kind']=='produce' and e['producer_hash']==h],
                      'actual current diagnostic descriptor Produce '+n)
            desc_sources[n]=found
        hashes['needed']=get_row(rows,'proof/needed')['channel_hash']
        def comm(*names,arity=None):
            fixed={hashes[n] for n in names}; expected=len(names) if arity is None else arity
            actual=one([e for e in res['events'] if e['kind']=='comm' and
                       fixed <= set(e['channel_hashes']) and len(e['channel_hashes'])==expected],
                       'exact companion channels/arity '+str(names))
            need(len(actual['produces'])==expected,'actual consuming join arity differs')
            return {'comm':actual,'known_companions':list(names),
                    'opaque_channel_hashes':[h for h in actual['channel_hashes'] if h not in fixed]}
        links={'factor_metadata_join':comm('inB','inC','inD')}
        guard=one(guards,'actual native guard annotation')
        matched=[e for e in res['events'] if e['kind']=='comm' and e['consume_hash']==guard['receive']]
        if verdict=='NAMED_GUARD_STARVED_PENDING_NOT_REFUSAL':
            need(not matched,'starved guard cannot consume actual machine')
        else:
            g=one(matched,'actual paid guard receive COMM')
            need(len(g['channel_hashes'])==1 and len(g['produces'])==1,'guard receive arity')
            links.update(guard_machine={'comm':g,'guard_charge':guard,'opaque_channel_hashes':g['channel_hashes']},
                         typed_slots_register=comm('checkedInput','registry',arity=5),
                         product_seal_check=comm('product','registry'))
            if verdict=='REJECTED_WRONG_SEAL_RETAINED':
                links['rejection_retains_job']=comm('needed')
                # Permit/finalPermit are untyped private names; absence of
                # their consumption plus absence of W is the bounded discriminator.
                need(not any(e['kind']=='comm' and (hashes['permit'] in e['channel_hashes'] or hashes['finalPermit'] in e['channel_hashes']) for e in res['events']),
                     'rejected product consumed strict permit')
            else:
                links.update(typed_all_to_one=comm('permit',arity=2),
                             consuming_strict_terminal=comm('finalPermit','registry','needed',arity=5))
        return {'untyped_private_channel_hashes':hashes,'actual_descriptor_produces':desc_sources,
                'actual_comms':links,'qualification':'typed channels remain opaque; exact source, native rule 5, companion joins and guard hash only'}
    def success(self,rows,physical,scope,inv):
        b=self.binding
        self.exactly(rows,physical+'/observation',[scope,84,0,'BCD',0,206,202,1])
        self.exactly(rows,physical+'/discharged',[b['job'],scope,inv])
        need(not self.proof_data(rows,'needed') and not self.proof_data(rows,'retrySignal'),'logical obligation not consumed')
    def dispatch(self,r):
        if r['op'].startswith('lab.'):return self.lab(r)
        return super().dispatch(r)
