#!/usr/bin/env python3
"""External JSONL diagnostic driver: actual 18/20-prefix then local lab grants.

Never relabels a wrong-seal rejection or matcher starvation as the scheduled
s020 transient-refusal contract. Does not modify either official schedule.
"""
import argparse,json,sys,uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from drive import Bridge, PROTOCOL, PINNED_RUNTIME, handshake, step_check, need

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--assembly',required=True,type=Path)
    p.add_argument('--runtime',required=True,type=Path)
    p.add_argument('--binary',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--mode',required=True,choices=['direct','retry','wrong-context','delayed','named-starved'])
    p.add_argument('--wallet-funds',required=True,type=int)
    p.add_argument('--guard-funds',required=True,type=int)
    a=p.parse_args();root=a.assembly.resolve();a.out.mkdir(parents=True,exist_ok=False)
    schedule=json.loads((root/'scenarios/schedules/bounded-BCD.json').read_text())
    run_id=str(uuid.uuid4());count=0;completed=0;events=[];lab=[];receipt={'run_id':run_id,'mode':a.mode,'verdict':'INCOMPLETE_CAPTURE'}
    cmd=[sys.executable,'-u',str(root/'scenarios/native-adapter/adapter.py'),'--assembly',str(root),
         '--runtime',str(a.runtime.resolve()),'--binary',str(a.binary.resolve()),
         '--evidence',str((a.out/'native.jsonl').resolve()),'--wallet-funds',str(a.wallet_funds),
         '--guard-funds',str(a.guard_funds),'--handoff-mode',a.mode]
    status=1
    with (a.out/'exchange.jsonl').open('x') as f,(a.out/'adapter.stderr').open('xb') as err:
        bridge=Bridge(cmd,120,err)
        def call(op,**kw):
            nonlocal count
            req=dict(op=op,request_id=count,run_id=run_id,**kw);count+=1
            f.write(json.dumps({'request':req})+'\n');f.flush()
            res=bridge.exchange(req)
            f.write(json.dumps({'response':res})+'\n');f.flush()
            need(res['status']=='ok',res.get('error','adapter failed'))
            return res
        try:
            hello=call('hello',protocol=PROTOCOL,runtime_commit=PINNED_RUNTIME);handshake(hello);receipt['adapter_claims']=hello
            start=call('start',scenario=schedule['name'],identities=schedule['identities'],
                       silent_fixture_identities=schedule['silent_fixture_identities'],boundary_policy=schedule['boundary_policy'])
            need(start['events']==[],'unexpected bootstrap mapped events')
            for x in schedule['steps'][:18 if a.mode=='delayed' else 20]:
                reply=call('input',input=x);step_check(x,reply['events']);events.extend(reply['events']);completed+=1
            lab.append(call('lab.handoff')['lab_result'])
            if a.mode=='retry':lab.append(call('lab.retry')['lab_result'])
            if a.mode in ('direct','retry'):lab.append(call('lab.duplicate')['lab_result'])
            receipt['verdict']='PASS_BOUNDED_NATIVE_HANDOFF_CONTROL_ONLY'
            status=0
        except Exception as ex:
            receipt['error']=str(ex)
        finally:
            bridge.close()
            receipt.update(completed_schedule_prefix=completed,normalized_G_events=len(events),lab_dispositions=[x['verdict'] for x in lab],requests=count,
                           full_schedule=False,gate_acceptance=False)
            (a.out/'events.json').write_text(json.dumps(events,indent=2)+'\n')
            (a.out/'lab-results.json').write_text(json.dumps(lab,indent=2)+'\n')
            (a.out/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))
    return status
if __name__=='__main__':sys.exit(main())
