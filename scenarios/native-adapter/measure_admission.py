#!/usr/bin/env python3
"""Bounded adverse controls, actual shared G input + real scoped grants.
Official prefixes are run separately by unchanged drive.py."""
import argparse,json,sys,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from drive import Bridge, PROTOCOL, PINNED_RUNTIME, handshake, step_check, need
CASES={
    'early-fit':[(0,1,None,'FIT_CHECKED')],
    'forged-retry':[(0,1,None,'WRONG_PRODUCT_RETAINED'),(1,0,None,'REFUSED_RETAINED'),(2,1,None,'FIT_CHECKED'),(2,1,None,'DUPLICATE_INERT')],
    'invalid':[(0,1,'foreign','INVALID_GRANT_INERT'),(0,1,'wrong-job','INVALID_GRANT_INERT'),(0,0,None,'REFUSED_RETAINED'),
               (1,1,'stale','INVALID_GRANT_INERT'),(1,1,'wrong-snapshot','INVALID_GRANT_INERT'),(1,2,None,'INVALID_GRANT_INERT'),(1,0,None,'REFUSED_RETAINED'),(2,1,None,'FIT_CHECKED')],
    'exhausted':[(0,0,None,'REFUSED_RETAINED'),(1,0,None,'REFUSED_RETAINED'),(2,0,None,'REFUSED_RETAINED')],
    'duplicate':[(0,0,None,'REFUSED_RETAINED'),(0,1,None,'DUPLICATE_INERT'),(1,1,None,'FIT_CHECKED'),(1,1,None,'DUPLICATE_INERT')],
    'missing-ready':[(0,1,None,'PENDING_NO_READY')],
    'wrong-context':[(0,1,None,'WRONG_CONTEXT_REJECTED')],
    'typed-probe':[(0,1,None,'FIT_CHECKED')],
}
def main():
    p=argparse.ArgumentParser()
    for k in ('assembly','runtime','binary','out'):p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--mode',required=True,choices=CASES)
    p.add_argument('--wallet-funds',required=True,type=int);p.add_argument('--guard-funds',required=True,type=int)
    a=p.parse_args();root=a.assembly.resolve();a.out.mkdir(parents=True,exist_ok=False)
    schedule=json.loads((root/'scenarios/schedules/bounded-BCD.json').read_text())
    run=str(uuid.uuid4());count=0;completed=0;events=[];outcomes=[]
    receipt=dict(run_id=run,mode=a.mode,verdict='INCOMPLETE_CAPTURE',full_schedule=False,gate_acceptance=False)
    cmd=[sys.executable,'-u',str(root/'scenarios/native-adapter/adapter.py'),'--assembly',str(root),'--runtime',str(a.runtime.resolve()),
         '--binary',str(a.binary.resolve()),'--evidence',str((a.out/'native.jsonl').resolve()),'--wallet-funds',str(a.wallet_funds),'--guard-funds',str(a.guard_funds),'--admission-mode',a.mode]
    status=1
    with (a.out/'exchange.jsonl').open('x') as f,(a.out/'adapter.stderr').open('xb') as err:
        bridge=Bridge(cmd,180,err)
        def call(op,**kw):
            nonlocal count
            req=dict(op=op,request_id=count,run_id=run,**kw);count+=1
            f.write(json.dumps({'request':req})+'\n');f.flush()
            resp=bridge.exchange(req);f.write(json.dumps({'response':resp})+'\n');f.flush()
            need(resp['status']=='ok',resp.get('error','adapter failed'));return resp
        try:
            hello=call('hello',protocol=PROTOCOL,runtime_commit=PINNED_RUNTIME);handshake(hello);receipt['adapter_claims']=hello
            start=call('start',scenario=schedule['name'],identities=schedule['identities'],silent_fixture_identities=schedule['silent_fixture_identities'],boundary_policy=schedule['boundary_policy'])
            need(start['events']==[],'unexpected bootstrap mapped events')
            for x in schedule['steps'][:18 if a.mode=='missing-ready' else 20]:
                reply=call('input',input=x);step_check(x,reply['events']);events.extend(reply['events']);completed+=1
            for i,allow,mut,expected in CASES[a.mode]:
                reply=call('control.grant',attempt=i,allowance=allow,mutation=mut);outcomes.append(reply['admission']);events.extend(reply['events'])
                need(reply['admission']['verdict']==expected,'actual outcome differs: '+reply['admission']['verdict']+' vs '+expected)
            if a.mode=='typed-probe':
                reply=call('control.typed-probe');outcomes.append(reply['admission'])
                need(reply['admission']['verdict']=='TYPED_OUTPUTS_CONSUMED_AND_REPOSTED','typed output probe failed')
            receipt['verdict']='PASS_BOUNDED_NATIVE_ADMISSION_CONTROL_ONLY';status=0
        except Exception as ex:receipt['error']=str(ex)
        finally:
            bridge.close()
            receipt.update(completed_schedule_prefix=completed,normalized_events=len(events),dispositions=[x['verdict'] for x in outcomes],requests=count)
            (a.out/'events.json').write_text(json.dumps(events,indent=2)+'\n')
            (a.out/'admission-results.json').write_text(json.dumps(outcomes,indent=2)+'\n')
            (a.out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2));return status
if __name__=='__main__':sys.exit(main())
