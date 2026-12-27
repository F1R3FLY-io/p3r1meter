"""R05 actual scoped finite application admission; continues measured R04.
Allowance is an experimental input, not a native wallet balance or proof result.
Private typed names never escape. No protocol service after acquisition here."""
import json
from adapter import Adapter, data, get_row, raw_comm, raw_produce, one, need, git, sha, REV
from handoff import APP, FIELDS, ATTEMPT_CHANNELS, HandoffAdapter, p, r03, q, KINDS
from observe import digest

EXTRA=('allocate','leaf-B','leaf-C','leaf-D','consume-B','consume-C','consume-D','all-consumed','one-terminal','one-consumed')
PHYSICAL=('a0','a1','a2')
MODES=('official','early-fit','forged-retry','invalid','exhausted','duplicate','missing-ready','wrong-context','typed-probe')

def binding(plan,run):
    plan=dict(plan,run_id=run)
    job=p.logical_job(plan)
    domain=plan['shared']['scope']['domain']
    ready=['C',domain,p.TABLE,84,0,'genesis',0,0,19,0,10,11,12,[0,1,2,10,11,12]]
    inv=[f'{run}/B/acquire.check/{20+i}' for i in range(3)]
    scope=[p.scope(plan,x) for x in inv]
    # Independently specified scoped grant; actual native ready/retry must
    # agree in full, never rehydrate a snapshot or witness from this frame.
    frames=[[run,'B',p.THEORY_ID,job,scope[i],inv[i],*ready] for i in range(3)]
    return plan,dict(job=job,ready=ready,inv=inv,scope=scope,frames=frames)

def add_service(body,plan,prefix,run,mode):
    plan,b=binding(plan,run)
    def emit(k,expr):return '@'+q(prefix+k)+'!('+expr+')'
    def lit(k,v):return emit(k,q(v))
    def frame_expr(i,fields=FIELDS):
        return '['+','.join(list(map(q,[run,'B',p.THEORY_ID,b['job'],b['scope'][i],b['inv'][i]]))+list(fields))+']'
    vals=','.join(FIELDS)
    fields=','.join('@'+x for x in FIELDS)
    condition=' and '.join(f'{n} == {q(v)}' for n,v in zip(FIELDS,b['ready']))
    caps=('needed','retrySignal','proofReady','payer0','payer1','payer2','gate0','gate1','gate2','attempt0','attempt1','attempt2','retry1','retry2','retry3')
    descriptors=['@'+q(prefix+'cap/'+n)+'!(*'+n+')' for n in caps]
    workers=[]
    for i,ph in enumerate(PHYSICAL):
        sc,iv=b['scope'][i],b['inv'][i]
        # Persistent validator is separate from the one-shot consuming worker.
        # Invalid data never touches ready/needed/retry; valid later service
        # remains enabled. The only accepted capacity is 0 or 1.
        workers.append(f'''for (@grantFrame,@allowance <= @{q(prefix+'grant/'+str(i))}) {{
            if (grantFrame == {q(b['frames'][i])} and (allowance == 0 or allowance == 1)) {{
                gate{i}!(grantFrame,allowance)
            }} else {{ {emit(ph+'/invalid','[grantFrame,allowance]')} }}
        }}''')
        # Existing checked attempt generator: exact forward term, actual
        # body ID expressions, native guard, sealed registry; source hooks
        # have no result authority independent of their owning native joins.
        allocation=[lit(ph+'/allocate',[sc,iv,84,[[a,g,r,v] for a,g,r,v in zip('BCD',p.GOALS,p.PROOFS,p.BODIES)],133,201,132,202])]
        allocation += ['@'+q(prefix+'cap/'+ph+'/'+n)+'!(*'+n+')' for n in ATTEMPT_CHANNELS]
        guard=[emit(ph+'/leaf-'+a,f'[sc{a},iv{a},{q(a)},g{a},pr{a},id{a},d{a}]') for a in 'BCD']
        registered=[emit(ph+'/consume-'+a,f'[checkedScope,checkedInv,{q(a)},p{a.lower()},d{a.lower()}]') for a in 'BCD']
        all_consumed=[emit(ph+'/all-consumed','[sc,iv,133,201]'),emit(ph+'/one-terminal','[sc,iv,132,202]')]
        manifest=p.typed('manifest(r('+p.hole('h')+'),'+p.hole('target')+',BCD,i('+p.hole('anchor')+'),r('+p.hole('tupleRef')+'),r('+p.hole('wref')+'),'+p.hole('mdepth')+')')
        proof_frame='job,sc,iv,h,target,"BCD",anchor,tupleRef,wref,mdepth,provedB,provedC,provedD,snapshot'
        final=[emit(ph+'/one-consumed','[sc,iv,132,wref]'),
               'proofReady!('+proof_frame+')',
               'proofOne!('+p.typed(plan['oneterm'])+')','proofManifest!('+manifest+')']
        # The exact One is matched as a literal typed pattern, so re-emission
        # uses that identical term only after the consuming strict terminal.
        hooks={k:' | '.join(v) for k,v in [('allocation',allocation),('guard',guard),('all_registered',registered),('all_consumed',all_consumed),('final',final)]}
        forged=(mode=='forged-retry' and i==0)
        if forged:
            hooks['reject_signal']=f'retry{i+1}!(retainedJob,rscope,rinv,"Rejected",{vals})'
        src=p.attempt(plan,'forged-after-registration' if forged else 'positive',iv,
                      body_expressions=['provedB','provedC','provedD'],reject_retry=forged,source_hooks=hooks)
        old='m matches (<||> <||> <||> <||> CProofSlice:NMachine`done(h0,B0,BCD,B1,C1,D1)`)'
        need(src.count(old)==1,'exact native guard')
        src=src.replace(old,'{% '+old+' %}[payer'+str(i)+']').replace(p.PREFIX,prefix+ph+'/')
        if i==0:
            workers.append(f'''for ({fields} <- readyB & @actualFrame,@capacity <- gate0) {{
                if ({condition} and actualFrame == {frame_expr(i)}) {{
                    needed!({q(b['job'])}) |
                    attempt0!({q(b['job'])},{q(sc)},{q(iv)},capacity,{vals}) |
                    {emit('work-admit','['+q(b['job'])+','+vals+']')} |
                    {emit(ph+'/start','['+q(b['job'])+','+q(sc)+','+q(iv)+',capacity,snapshot]')}
                }} else {{ readyB!({vals}) | {emit('snapshot-rejected','['+vals+']')} }}
            }}''')
        else:
            workers.append(f'''for (@held,@oldScope,@oldInv,@reason,{fields} <- retry{i} & @required <- needed & @actualFrame,@capacity <- gate{i}) {{
                if (held == {q(b['job'])} and required == held and oldScope == {q(b['scope'][i-1])} and oldInv == {q(b['inv'][i-1])} and (reason == "Admission" or reason == "Rejected") and {condition} and actualFrame == {frame_expr(i)}) {{
                    needed!(required) | attempt{i}!(required,{q(sc)},{q(iv)},capacity,{vals}) |
                    {emit(ph+'/start','[required,'+q(sc)+','+q(iv)+',capacity,snapshot]')}
                }} else {{ needed!(required) | retry{i}!(held,oldScope,oldInv,reason,{vals}) | {emit(ph+'/snapshot-rejected','[held,oldScope,oldInv,reason]')} }}
            }}''')
        workers.append(f'''for (@held,@attemptScope,@attemptInv,@capacity,{fields} <- attempt{i} & @required <- needed) {{
            if (held == {q(b['job'])} and required == held and attemptScope == {q(sc)} and attemptInv == {q(iv)} and {condition}) {{
                if (capacity == 0) {{
                    needed!(required) | retry{i+1}!(required,attemptScope,attemptInv,"Admission",{vals}) |
                    {emit(ph+'/refused','[required,attemptScope,attemptInv,capacity,snapshot,"Admission",true]')}
                }} else {{
                    if (capacity == 1) {{ needed!(required) | {emit(ph+'/fit','[required,attemptScope,attemptInv,capacity,snapshot]')} | {src} }}
                    else {{ needed!(required) | {emit(ph+'/decision-rejected','[held,attemptScope,attemptInv,capacity]')} }}
                }}
            }} else {{ needed!(required) | {emit(ph+'/decision-rejected','[held,attemptScope,attemptInv,capacity]')} }}
        }}''')
    # Optional independent probe only in the diagnostic run, not in either
    # unchanged schedule. Consume exact typed outputs with the ground frame,
    # verify the actual fields, leave the exact terms re-posted for inspection.
    if mode=='typed-probe':
        workers.append(f'''for (@{p.typed(plan['oneterm'])} <- proofOne &
            @{p.typed('manifest(r('+p.hole('h:Int')+'),'+p.hole('target:Int')+',BCD,i('+p.hole('anchor:Int')+'),r('+p.hole('tupleRef:Int')+'),r('+p.hole('wref:Int')+'),'+p.hole('mdepth:Int')+')')} <- proofManifest &
            @job,@sc,@iv,@fh,@ft,@tag,@fa,@fr,@fw,@fd,@pb,@pc,@pd,@snap <- proofReady &
            @true <- @{q(prefix+'typed-probe-grant')}) {{
            if (job == {q(b['job'])} and sc == {q(b['scope'][0])} and iv == {q(b['inv'][0])} and fh == h and ft == target and fa == anchor and fr == tupleRef and fw == wref and fd == mdepth and tag == "BCD" and [pb,pc,pd] == [10,11,12] and snap == [0,1,2,10,11,12]) {{
                {emit('typed-probe-ok','[job,sc,iv,h,target,tag,anchor,tupleRef,wref,mdepth,pb,pc,pd,snap]')} |
                proofReady!(job,sc,iv,fh,ft,tag,fa,fr,fw,fd,pb,pc,pd,snap) |
                proofOne!({p.typed(plan['oneterm'])}) | proofManifest!({manifest})
            }} else {{ {emit('typed-probe-bad','[job,sc,iv]')} }}
        }}''')
    if mode=='wrong-context':
        mark='readyB!("C",'+q(b['ready'][1])+','+q(p.TABLE)+',84,0,"genesis",0,0,19,'
        need(body.count(mark)==1,'exact actual ready producer')
        body=body.replace(mark,mark.replace(',84,0,',',128,0,'),1)
    need(body.endswith('\n}\n'),'exact lexical root')
    return body[:-3]+' |\n new '+','.join(caps)+',proofOne : CProofSlice,proofManifest : CProofSlice in {\n'+' |\n'.join(descriptors+workers)+'\n }\n}\n',plan,b,caps

class AdmissionAdapter(HandoffAdapter):
    def hello(self,r):
        reply=Adapter.hello(self,r)
        self.plan=r03.load_plan(self.args.assembly)
        self.proof_prefix='p3r1meter/r05/admission/'+self.run+'/'
        self.mode=self.args.admission_mode; self.attempts=0; self.done=False
        self.mapping_revision='dev4/r05/scoped-admission-native-consuming-proof-v1'
        self.previous_closure=None; self.work_event=None; self.ready_actual=None
        for rel in ('scenarios/native-adapter/admission.py','protocol/adapter/prepare.py','protocol/adapter/prepare_r03.py','adapters/dev1/bridge.py'):
            f=self.args.assembly/rel
            need(sha(f)==sha(APP/rel),'exact tracked admission source '+rel);git(self.args.assembly,'ls-files','--error-unmatch',rel)
        return dict(reply,mapping_revision=self.mapping_revision,qualification='finite scoped native admission, not production resource or consensus',admission_mode=self.mode)
    def extend_start(self,body):
        theory=self.args.assembly/'theories/CProofSlice.theory'
        need(sha(theory)==p.THEORY_SHA,'exact theory source')
        ch=self.proof_prefix+'install'
        source=f'new install(`rho:f1r3lang:theory:install`), ack in {{ install!("CProofSlice","{theory.read_bytes().hex()}".hexToBytes(), *ack) | for (@r <- ack) {{ @{q(ch)}!(r) }} }}'
        reads=[dict(name='install',public=ch,install=True)]
        res=self.native.eval(source,reads);self.install=one(data(res['rows'],'install'),'actual install')
        need(self.install['payload']==[{'accepted':p.THEORY_ID}],'actual theory rejected');raw_produce(res,self.install)
        body,self.plan,self.binding,caps=add_service(body,self.plan,self.proof_prefix,self.run,self.mode)
        self.reads+=reads+[dict(name='proof/'+n,capability=self.proof_prefix+'cap/'+n,wallet=n.startswith('payer')) for n in caps]
        self.keys=['work-admit','snapshot-rejected','typed-probe-ok','typed-probe-bad','typed-probe-grant']
        self.keys+=['grant/'+str(i) for i in range(3)]
        self.keys += [ph+'/'+k for ph in PHYSICAL for k in KINDS+EXTRA+('start','refused','fit','invalid','snapshot-rejected','decision-rejected')]
        self.reads += [dict(name='proof/'+k,public=self.proof_prefix+k) for k in self.keys]
        self.reads += [dict(name='proof/'+ph+'/cap/'+n,capability=self.proof_prefix+'cap/'+ph+'/'+n,optional=True,descriptor_only=True) for ph in PHYSICAL for n in ATTEMPT_CHANNELS]
        return body
    def input(self,r):
        if self.step<20:return Adapter.input(self,r)
        need(self.mode=='official','official schedule only in official mode')
        i=self.step-20;need(0<=i<3,f'UNSUPPORTED_NATIVE_CALL s{self.step:03} acquire.pack and subsequent A/P/S/I not wired')
        x=r['input'];need(r['run_id']==self.run and x==self.steps[self.step],'exact unchanged schedule input')
        allowance={'transient_refusal':0,'fit':1}[x['resource']]
        result=self.serve(i,allowance)
        need(result['admission']['verdict']==('REFUSED_RETAINED' if allowance==0 else 'FIT_CHECKED'),'actual service differs from scheduled outcome')
        self.step+=1
        return result
    def marker_at(self,res,rows,key,expected):
        old={x['producer_hash'] for x in self.proof_data(self.prev,key)}
        d=one([x for x in self.proof_data(rows,key) if x['producer_hash'] not in old],'fresh '+key)
        need(d['payload']==[expected],'actual fresh payload differs '+key)
        raw_produce(res,d)
        return d
    def produce_on(self,res,rows,key):
        ch=get_row(rows,'proof/'+key)['channel_hash']
        return one([e for e in res['events'] if e['kind']=='produce' and e['channel_hash']==ch],'actual Produce '+key)
    def unchanged_graph(self,rows):
        for n in self.private:
            if n!='readyB':need(data(rows,n)==data(self.prev,n),'unrelated actor state or queue changed')
    def proof_event(self,res,rows,i,label,d,datum,causes=(),extra=None):
        # Actual graph envelope + independently check scoped physical proof
        # invocation. Source marker itself binds actual scope/invocation.
        e=self.event(res,rows,'B',label,d,datum,causes,extra)
        e['scope']=dict(e['scope'],invocation=self.binding['inv'][i],stage='acquire.check')
        raw=e['native']['raw'];raw['physical_scope_binding']={'scope':self.binding['scope'][i],'invocation':self.binding['inv'][i],'logical_job':self.binding['job'],'independent_theory':p.THEORY_ID,'independent_table':p.TABLE,'qualification':'compare actual native marker and grant; not graph invocation'}
        e['native']['raw_sha256']=digest(raw)
        return e
    def serve(self,i,allowance,mutation=None):
        need(type(i)is int and 0<=i<3 and type(allowance)is int,'finite service')
        b=self.binding; ph=PHYSICAL[i]; sc=b['scope'][i];iv=b['inv'][i];job=b['job']
        frame=list(b['frames'][i])
        if mutation=='foreign':frame[0]='foreign-run'
        elif mutation=='stale':frame=b['frames'][max(0,i-1)]
        elif mutation=='wrong-job':frame[3]='invalid-job'
        elif mutation=='wrong-snapshot':frame=list(frame);frame[-1]=[0,1,2,10,11,99]
        elif mutation is not None:raise ValueError('unsupported diagnostic mutation')
        before=self.prev; prev_ready=data(before,'readyB');prior_job=self.proof_data(before,'needed')
        start=len(self.events)
        res=self.native.eval('@'+q(self.proof_prefix+'grant/'+str(i))+'!('+q(frame)+','+str(allowance)+')',self.reads)
        rows=res['rows'];self.unchanged_graph(rows)
        grant=self.produce_on(res,rows,'grant/'+str(i));gc=raw_comm(res,grant)
        guards=[g for e in res['events'] if e['kind']!='comm' for g in e.get('guards',[])]
        cor={'grant':grant,'validator_comm':gc}
        workkey={'work':job,'guard_key':dict(theory=p.THEORY_ID,table=p.TABLE,context=84,scan=19,snapshot=b['ready'][-1])}
        attemptkey=dict(workkey,attempt=sc)
        fresh=lambda k,x:self.marker_at(res,rows,k,x)
        if mutation or allowance not in (0,1):
            d=fresh(ph+'/invalid',[frame,allowance])
            need(data(rows,'readyB')==prev_ready and self.proof_data(rows,'needed')==prior_job and all(self.proof_data(rows,'retry'+str(j))==self.proof_data(before,'retry'+str(j)) for j in (1,2,3)),'malformed grant destroyed work')
            need(not guards and self.proof_data(rows,'proofReady')==self.proof_data(before,'proofReady'),'invalid grant reached guard or changed proof')
            for k in self.keys:
                if k!=ph+'/invalid':need(self.proof_data(rows,k)==self.proof_data(before,k),'invalid grant changed marker '+k)
            verdict='INVALID_GRANT_INERT';cor.update(invalid=d,invalid_produce=raw_produce(res,d))
        else:
            gate=self.produce_on(res,rows,'gate'+str(i));cor['gate']=gate
            if self.done or i<self.attempts or (i==0 and not prev_ready):
                need(not guards and self.proof_data(rows,'needed')==prior_job and all(self.proof_data(rows,'retry'+str(j))==self.proof_data(before,'retry'+str(j)) for j in (1,2,3)),'inert grant unexpectedly executed or changed retained work')
                need(len(self.proof_data(rows,'gate'+str(i)))>=1,'inert valid grant absent')
                need(self.proof_data(rows,'proofReady')==self.proof_data(before,'proofReady'),'inert grant changed proofReady')
                for k in self.keys:need(self.proof_data(rows,k)==self.proof_data(before,k),'inert grant changed marker '+k)
                verdict='DUPLICATE_INERT' if self.done or i<self.attempts else 'PENDING_NO_READY'
            elif i==0 and prev_ready[0]['payload']!=b['ready']:
                ready=one(prev_ready,'actual invalid readyB')
                d=fresh('snapshot-rejected',ready['payload'])
                need(raw_comm(res,ready)['index']==raw_comm(res,gate)['index'],'invalid ready not joined with actual grant gate')
                need(one(data(rows,'readyB'),'restored ready')['payload']==ready['payload'] and not self.proof_data(rows,'needed') and not guards,'wrong context established proof or lost ready')
                verdict='WRONG_CONTEXT_REJECTED';cor.update(rejected_ready=ready,marker=d)
            else:
                join=raw_comm(res,gate);cor['grant_gate_comm']=join
                if i==0:
                    ready=one(prev_ready,'actual readyB')
                    need(ready['payload']==b['ready'] and raw_comm(res,ready)['index']==join['index'] and not data(rows,'readyB'),'actual readyB boundary')
                    self.ready_actual=ready
                    adm=fresh('work-admit',[job,*ready['payload']])
                    self.work_event=self.proof_event(res,rows,i,'WORK_ADMIT',dict(workkey,kind='acquire.check'),adm,
                                  [one([e for e in self.events if e['label']=='CHECKING'],'source checking')['id']],dict(cor,ready=ready))
                    cor['ready']=ready
                    causes=[self.work_event['id']]
                else:
                    retry=one(self.proof_data(before,'retry'+str(i)),'actual retained retry')
                    n=one(prior_job,'actual retained required job')
                    need(retry['payload'][:3]==[job,b['scope'][i-1],b['inv'][i-1]] and retry['payload'][3] in ('Admission','Rejected') and retry['payload'][4:]==self.ready_actual['payload'] and n['payload']==[job],'retained identity changed')
                    need(raw_comm(res,retry)['index']==raw_comm(res,n)['index']==join['index'],'retained job, retry and actual gate not consumed together')
                    need(not self.proof_data(rows,'retry'+str(i)),'old retry not retired')
                    cor.update(prior_retry=retry,prior_job=n)
                    causes=[self.previous_closure['id']]
                token=self.produce_on(res,rows,'attempt'+str(i));decision=raw_comm(res,token)
                need(get_row(rows,'proof/needed')['channel_hash'] in decision['channel_hashes'] and len(decision['channel_hashes'])==2,'decision did not consume actual required token')
                cor.update(attempt_token=token,decision_comm=decision)
                a=fresh(ph+'/start',[job,sc,iv,allowance,b['ready'][-1]])
                ae=self.proof_event(res,rows,i,'ATTEMPT_START',attemptkey,a,causes,dict(cor))
                if allowance==0:
                    d=fresh(ph+'/refused',[job,sc,iv,0,b['ready'][-1],'Admission',True])
                    retry=one(self.proof_data(rows,'retry'+str(i+1)),'actual new private retry')
                    n=one(self.proof_data(rows,'needed'),'retained required job')
                    need(retry['payload']==[job,sc,iv,'Admission',*self.ready_actual['payload']] and n['payload']==[job],'refusal did not retain exact logical job/snapshot')
                    need(not guards and not self.proof_data(rows,'proofReady') and not self.proof_data(rows,ph+'/observation'),'pre-guard refusal invoked guard or terminal')
                    cor.update(retained=retry,retained_produce=raw_produce(res,retry),needed=n,needed_produce=raw_produce(res,n))
                    self.previous_closure=self.proof_event(res,rows,i,'ATTEMPT_REFUSED',dict(attemptkey,retained=True,reason='application-admission-allowance-zero'),d,[ae['id']],dict(cor))
                    verdict='REFUSED_RETAINED'
                else:
                    fit=fresh(ph+'/fit',[job,sc,iv,1,b['ready'][-1]])
                    need(len(guards)==1 and not guards[0]['starved'] and guards[0]['phlo']>0,'fit lacked paid native guard')
                    forged=self.mode=='forged-retry' and i==0
                    verdict='WRONG_PRODUCT_RETAINED' if forged else 'FIT_CHECKED'
                    cor['typed_attempt']=self.attribution(res,rows,ph,'REJECTED_WRONG_SEAL_RETAINED' if forged else 'CHECKED_NATIVE_DISCHARGE',guards)
                    fresh(ph+'/guard',[sc,iv,'checked','h0','B0','BCD','B1','C1','D1'])
                    fresh(ph+'/product-completed',[sc,iv,'All','BCD',133,201])
                    if forged:
                        d=fresh(ph+'/retained',[job,sc,iv,'Rejected'])
                        retry=one(self.proof_data(rows,'retry1'),'actual rejected product retry')
                        n=one(self.proof_data(rows,'needed'),'actual required job')
                        need(retry['payload']==[job,sc,iv,'Rejected',*self.ready_actual['payload']] and n['payload']==[job] and not self.proof_data(rows,'proofReady'),'wrong-product retry identity')
                        cor.update(retained=retry,retained_produce=raw_produce(res,retry),needed=n,needed_produce=raw_produce(res,n))
                        self.previous_closure=self.proof_event(res,rows,i,'ATTEMPT_RETIRED',dict(attemptkey,retained=True,reason='wrong-product-seal'),d,[ae['id']],dict(cor))
                    else:
                        self.checked_events(res,rows,i,ae,workkey,cor)
                        self.done=True
                self.attempts+=1
        self.prev=rows
        summary=dict(verdict=verdict,execution=res['execution'],pre_root=res['pre_root'],root=res['post_root'],guard_charges=guards,
                     native_cost=res['cost']+res['ledger_booked'],correlation=cor,binding=b,
                     payers=[get_row(rows,'proof/payer'+str(j)) for j in range(3)],replay=res['replay'])
        return dict(events=self.events[start:],native_execution=res['execution'],root=res['post_root'],admission=summary)
    def checked_events(self,res,rows,i,ae,workkey,cor):
        b=self.binding;ph=PHYSICAL[i];sc=b['scope'][i];iv=b['inv'][i];job=b['job']
        fresh=lambda k,x:self.marker_at(res,rows,ph+'/'+k,x)
        emit=lambda label,d,datum,causes,extra=None:self.proof_event(res,rows,i,label,d,datum,causes,extra)
        def goal(member,op,formula):return dict(context=84,member=member,open=list(op),sign='+',threshold='t',formula=formula)
        leaf_goals=[goal(a,'BCD',{'ApprBy':0}) for a in 'BCD']
        all_goal=goal('B','BCD',{'BoxM':{'ApprBy':0}});one_goal=goal('B','ABCD',{'Co':{'ApprBy':0}})
        expected={a:dict(goal=g,role='APBy',producer=sc+'/leaf/'+a,context=84) for a,g in zip('BCD',leaf_goals)}
        expected.update(All=dict(goal=all_goal,role='All',producer=sc+'/All',context=84),One=dict(goal=one_goal,role='One',producer=sc+'/One',context=84))
        d=fresh('allocate',[sc,iv,84,[[a,g,r,v] for a,g,r,v in zip('BCD',p.GOALS,p.PROOFS,p.BODIES)],133,201,132,202])
        pre=emit('PREALLOC_SLOTS',dict(slots=expected),d,[ae['id']],dict(typed=cor['typed_attempt']))
        links=cor['typed_attempt']['actual_comms']; guard=links['guard_machine']; check=guard['comm']['consume_hash']
        def terminal(slot,ref,datum,causes,extra,factors=None,body=None):
            v=dict(slot=slot,result='Ok',checked=True,expected=expected[slot],witness=p.TABLE+':'+str(ref),check_ref=check)
            if factors is not None:v['factors']=factors
            if body is not None:v['body_ref']=body
            return emit('SLOT_TERMINAL',v,datum,causes,extra)
        def consume(slot,t,datum,extra):
            return emit('SLOT_CONSUME',dict(slot=slot,terminal=t['id']),datum,[t['id']],extra)
        leafs=[];cons=[]
        for a,g,r,body in zip('BCD',p.GOALS,p.PROOFS,p.BODIES):
            t=terminal(a,r,fresh('leaf-'+a,[sc,iv,a,g,r,body,1]),[pre['id']],guard,body=body);leafs.append(t['id'])
            c=consume(a,t,fresh('consume-'+a,[sc,iv,a,r,1]),links['typed_slots_register']);cons.append(c['id'])
        t=terminal('All',201,fresh('product-completed',[sc,iv,'All','BCD',133,201]),cons,links['typed_slots_register'],leafs)
        c=consume('All',t,fresh('all-consumed',[sc,iv,133,201]),links['typed_all_to_one'])
        t=terminal('One',202,fresh('one-terminal',[sc,iv,132,202]),[c['id']],links['typed_all_to_one'],[t['id']])
        c=consume('One',t,fresh('one-consumed',[sc,iv,132,202]),links['consuming_strict_terminal'])
        frame=[job,sc,iv,84,0,'BCD',0,206,202,1,10,11,12,self.ready_actual['payload'][-1]]
        actual=one(self.proof_data(rows,'proofReady'),'actual private proofReady')
        need(actual['payload']==frame and not self.proof_data(rows,'needed') and not any(self.proof_data(rows,'retry'+str(j)) for j in (1,2,3)),'actual terminal frame or debt')
        raw_produce(res,actual)
        need(self.plan['manifest']=='manifest(r(84),0,BCD,i(0),r(206),r(202),1)' and self.plan['shared']['manifest']==207,'independent manifest table record differs')
        cor['proof_ready']=actual;cor['proof_ready_produce']=raw_produce(res,actual)
        proof=emit('PROOF_OK',dict(terminal=t['id'],expected_goal=one_goal,context=84,coalition=list('BCD'),anchor=actual['payload'][6],approvers=actual['payload'][10:13],support=actual['payload'][-1],manifest=207,check_kind='native-ddl',check_ref=check),fresh('observation',[sc,84,0,'BCD',0,206,202,1]),[c['id']],dict(cor))
        emit('WORK_DISCHARGE',dict(workkey,reason='completion',cause=proof['id']),fresh('discharged',[job,sc,iv]),[proof['id']],links['consuming_strict_terminal'])
    def diagnostic(self,r):
        need(self.mode!='official' and self.started and r['run_id']==self.run and self.step==(18 if self.mode=='missing-ready' else 20),'diagnostic only after actual prefix')
        if r['op']=='control.grant':
            need(set(r)=={'op','request_id','run_id','attempt','allowance','mutation'},'no arbitrary payload')
            return self.serve(r['attempt'],r['allowance'],r['mutation'])
        if r['op']=='control.typed-probe':
            need(self.mode=='typed-probe' and self.done,'probe requires actual checked terminal')
            prev=one(self.proof_data(self.prev,'proofReady'),'actual prior proofReady')
            res=self.native.eval('@'+q(self.proof_prefix+'typed-probe-grant')+'!(true)',self.reads)
            rows=res['rows']; self.unchanged_graph(rows)
            d=self.marker_at(res,rows,'typed-probe-ok',prev['payload'])
            grant=self.produce_on(res,rows,'typed-probe-grant')
            c=raw_comm(res,prev);need(c['index']==raw_comm(res,grant)['index'] and len(c['channel_hashes'])==4,'actual typed output probe join arity')
            need(one(self.proof_data(rows,'proofReady'),'reposted proofReady')['payload']==prev['payload'],'typed probe lost output')
            self.prev=rows
            return dict(events=[],admission=dict(verdict='TYPED_OUTPUTS_CONSUMED_AND_REPOSTED',root=res['post_root'],execution=res['execution'],join=c,marker=d))
        raise ValueError('unknown control')
    def dispatch(self,r):
        if r['op'].startswith('control.'):return self.diagnostic(r)
        return Adapter.dispatch(self,r)
