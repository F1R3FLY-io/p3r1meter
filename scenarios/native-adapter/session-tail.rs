// App-only streaming extension to the exact Dev4 measured runner support API.
// No supplied expectations, no network, single fresh play/follower pair.
// Generated source uses the verified runner prefix (see build_session.py).
use std::io::{self, BufRead, Write};
use rspace_plus_plus::rspace::hashing::stable_hash_provider::hash as channel_hash;

fn reply(v: &Value) {
    let mut out = io::stdout().lock();
    writeln!(out, "{}", v).expect("JSONL write");
    out.flush().expect("JSONL flush");
}
async fn snapshot(rt: &RhoRuntimeImpl, specs: &[Value], meter: &MembraneMeter) -> Value {
    let mut rows=Vec::new();
    for spec in specs {
        let name=text(spec,"name");
        let (ch, descriptor)=if let Some(cap)=spec["capability"].as_str() {
            let ds=rt.get_data(&RhoString::create_par(cap.to_owned())).await;
            if ds.is_empty() && spec["optional"].as_bool().unwrap_or(false) {
                rows.push(json!({"name":name,"channel_hash":Value::Null,"descriptor":Value::Null,
                    "wallet_available":Value::Null,"data":[]}));
                continue;
            }
            assert_eq!(ds.len(),1,"unique private capability descriptor {cap}");
            assert_eq!(ds[0].a.pars.len(),1,"private channel descriptor arity");
            (ds[0].a.pars[0].clone(),json!({
                "channel":cap,"producer_hash":hex(&ds[0].source.hash.bytes()),
                "source":format!("{:?}",ds[0].source)
            }))
        } else {
            (RhoString::create_par(text(spec,"public").to_owned()),Value::Null)
        };
        let actual_hash=hex(&channel_hash(&ch).bytes());
        let wallet_available=if spec["wallet"].as_bool().unwrap_or(false) {
            assert!(descriptor.is_object(),"wallet measurement requires tracked private descriptor");
            let name=match &ch.unforgeables[0].unf_instance {
                Some(UnfInstance::GPrivateBody(name)) => name,
                _ => panic!("wallet descriptor is not a private name"),
            };
            assert_eq!(ch.unforgeables.len(),1,"unique private wallet");
            json!(meter.available(&WalletOwner::from_unforgeable(name)))
        } else {Value::Null};
        if spec["descriptor_only"].as_bool().unwrap_or(false) {
            assert!(descriptor.is_object(),"descriptor-only query requires actual capability");
            rows.push(json!({"name":name,"channel_hash":actual_hash,"descriptor":descriptor,
                "wallet_available":wallet_available,"data":[]}));
            continue;
        }
        let mut data:Vec<Value>=rt.get_data(&ch).await.iter().map(|d| {
            assert_eq!(actual_hash,hex(&d.source.channel_hash.bytes()),"datum channel identity");
            json!({"producer_hash":hex(&d.source.hash.bytes()),
                "channel_hash":hex(&d.source.channel_hash.bytes()),
                "payload":d.a.pars.iter().map(|p| {
                    if spec["install"].as_bool().unwrap_or(false) {
                        let (ok,detail)=RhoTuple2::unapply(p).expect("installation response");
                        if RhoBoolean::unapply(&ok).expect("install result bool") {
                            let hash=RhoByteArray::unapply(&detail).expect("accepted digest");
                            assert_eq!(hash.len(),32);
                            json!({"accepted":hex(&hash)})
                        } else {json!({"refused":RhoString::unapply(&detail).expect("refusal")})}
                    } else {ground(p)}
                }).collect::<Vec<_>>(),
                "par_bytes":d.a.pars.iter().map(|p|p.encoded_len()).collect::<Vec<_>>(),
                "source":format!("{:?}",d.source)})
        }).collect();
        data.sort_by_key(|d|text(d,"producer_hash").to_owned());
        rows.push(json!({"name":name,"channel_hash":actual_hash,"descriptor":descriptor,"wallet_available":wallet_available,"data":data}));
    }
    json!(rows)
}
fn trace(log: &[Event]) -> Vec<Value> {
    log.iter().enumerate().map(|(i,e)| {
        let raw=format!("{e:?}");
        match e {
            Event::IoEvent(IOEvent::Produce(p)) =>json!({"index":i,"kind":"produce",
                "producer_hash":hex(&p.hash.bytes()),"channel_hash":hex(&p.channel_hash.bytes()),
                "guards":p.guard_charges.iter().map(|g|json!({"receive":hex(&g.receive.bytes()),"phlo":g.phlo,"starved":g.starved})).collect::<Vec<_>>(),"debug":raw}),
            Event::IoEvent(IOEvent::Consume(c)) =>json!({"index":i,"kind":"consume",
                "consume_hash":hex(&c.hash.bytes()),"channel_hashes":c.channel_hashes.iter().map(|h|hex(&h.bytes())).collect::<Vec<_>>(),
                "guards":c.guard_charges.iter().map(|g|json!({"receive":hex(&g.receive.bytes()),"phlo":g.phlo,"starved":g.starved})).collect::<Vec<_>>(),"debug":raw}),
            Event::Comm(c) =>json!({"index":i,"kind":"comm",
                "consume_hash":hex(&c.consume.hash.bytes()),
                "channel_hashes":c.consume.channel_hashes.iter().map(|h|hex(&h.bytes())).collect::<Vec<_>>(),
                "consume_guards":c.consume.guard_charges.iter().map(|g|json!({"receive":hex(&g.receive.bytes()),"phlo":g.phlo,"starved":g.starved})).collect::<Vec<_>>(),
                "produces":c.produces.iter().map(|p|json!({"producer_hash":hex(&p.hash.bytes()),"channel_hash":hex(&p.channel_hash.bytes()),
                "guards":p.guard_charges.iter().map(|g|json!({"receive":hex(&g.receive.bytes()),"phlo":g.phlo,"starved":g.starved})).collect::<Vec<_>>() })).collect::<Vec<_>>(),
                "debug":raw}),
        }
    }).collect()
}
fn comparable(rows:&Value)->Value {
    // Guard-charge annotations on recorded IO and datum metadata are not
    // required to be byte-identical representations in the replay store.
    let mut x=rows.clone();
    for row in x.as_array_mut().unwrap() {
        if let Some(d)=row["descriptor"].as_object_mut(){d.remove("source");}
        for d in row["data"].as_array_mut().unwrap(){d.as_object_mut().unwrap().remove("source");}
    }
    x
}
fn main() {
    assert_eq!(std::env::args().len(),1,"streaming runner takes stdin JSONL");
    tokio::runtime::Builder::new_multi_thread().worker_threads(2).enable_all().build().unwrap().block_on(serve());
}
async fn serve() {
    let seed_hex=std::env::var("P3_SESSION_SEED").expect("fresh synthetic session seed");
    assert_eq!(seed_hex.len(),64);
    let mut run_seed=[0u8;32];
    for i in 0..32 {run_seed[i]=u8::from_str_radix(&seed_hex[i*2..i*2+2],16).expect("hex session seed");}
    let mut kvm=InMemoryStoreManager::new();
    let stores=kvm.r_space_stores().await.expect("in-memory stores");
    type Space=RSpace<Par,BindPattern,ListParWithRandom,TaggedContinuation>;
    let (space,_)=Space::create_with_replay(stores.clone(),Arc::new(Box::new(Matcher))).unwrap();
    let (_,replay)=Space::create_with_replay(stores,Arc::new(Box::new(Matcher))).unwrap();
    let mut play=create_rho_runtime(space,Arc::new(HashMap::new()),true,&mut vec![],ExternalServices::noop()).await.unwrap();
    let mut follower=create_replay_rho_runtime(replay,Arc::new(HashMap::new()),true,&mut vec![],ExternalServices::noop()).await.unwrap();
    play.set_seal_records(true);
    follower.set_seal_records(true);
    let mut prev=play.create_checkpoint().await.root;
    follower.reset(&prev).await.unwrap();
    reply(&json!({"kind":"ready","protocol":"p3r1meter/native-session/v1","initial_root":hex(&prev.bytes()),"topology":"isolated-in-process","synthetic_seed":seed_hex}));
    let mut count:u16=0;
    for line in io::stdin().lock().lines() {
        let req:Value=serde_json::from_str(&line.expect("JSONL read")).expect("JSONL request");
        if req["op"]=="close" {reply(&json!({"kind":"closed","root":hex(&prev.bytes())}));return;}
        assert_eq!(req["op"],"eval");
        count+=1;
        assert!(count<=255,"bounded distinct eval seeds");
        let seed=count as u8;
        let mut bytes=run_seed;
        bytes[31]^=seed;
        let body=text(&req,"source");
        let specs=req["read"].as_array().expect("read-only observation specs");
        let wallet_funds=req["lab_wallet_funds"].as_u64().unwrap_or(FUND);
        let guard_funds=req["guard_funds"].as_u64().unwrap_or(FUND);
        assert!(wallet_funds<=MAX_LAB_FUND && guard_funds<=MAX_LAB_FUND,"bounded lab capacity");
        let owner=WalletOwner::from_deployer_id(&ALICE).expect("synthetic deployer");
        let meter=prepare(&play,seed,false,wallet_funds,guard_funds,false).await;
        let available_before=meter.available(&owner);
        let result=play.evaluate(body,initial(),env(),Blake2b512Random::create_from_bytes(&bytes)).await.expect("play evaluate");
        let log=play.take_event_log().await;
        let raw=trace(&log);
        let booked:u64=play.cost.comm_ledger().take_work().values().sum();
        let root=play.create_checkpoint().await.root;
        // Emit pre-extraction trace first so even a failed private capability
        // read or replay assertion leaves the actual reducer evidence.
        reply(&json!({"kind":"play_trace","execution":count,"pre_root":hex(&prev.bytes()),
            "post_root":hex(&root.bytes()),"events":raw,"cost":result.cost.value,"ledger_booked":booked,
            "errors":format!("{:?}",result.errors),"lab_wallet_funds":wallet_funds,"guard_funds":guard_funds,
            "deployer_available_before":available_before,"deployer_available_after":meter.available(&owner)}));
        // On reducer error retain actual evidence, do not attempt projection.
        if !result.errors.is_empty() {
            reply(&json!({"kind":"failed","execution":count,"pre_root":hex(&prev.bytes()),"post_root":hex(&root.bytes()),
                "errors":format!("{:?}",result.errors),"events":raw,"cost":result.cost.value,"ledger_booked":booked}));
            return;
        }
        let shown=snapshot(&play,specs,&meter).await;
        let rmeter=prepare(&follower,seed,true,wallet_funds,guard_funds,false).await;
        let ravailable_before=rmeter.available(&owner);
        let replayed=replay_charged(&mut follower,log,body,initial(),env(),Blake2b512Random::create_from_bytes(&bytes)).await.expect("replay evaluates");
        let replay_check=follower.check_replay_data().await;
        let rbooked:u64=follower.cost.comm_ledger().take_work().values().sum();
        let rroot=follower.create_checkpoint().await.root;
        let rshown=snapshot(&follower,specs,&rmeter).await;
        let matched=replay_check.is_ok() && replayed.errors.is_empty() && root==rroot
            && comparable(&shown)==comparable(&rshown)
            && available_before==ravailable_before && meter.available(&owner)==rmeter.available(&owner)
            && result.cost.value as i128+booked as i128==replayed.cost.value as i128+rbooked as i128;
        reply(&json!({"kind":if matched{"evaluated"}else{"failed"},"execution":count,
            "pre_root":hex(&prev.bytes()),"post_root":hex(&root.bytes()),"events":raw,"rows":shown,
            "cost":result.cost.value,"ledger_booked":booked,"lab_wallet_funds":wallet_funds,
            "guard_funds":guard_funds,"deployer_available_before":available_before,
            "deployer_available_after":meter.available(&owner),
            "replay":{"matches":matched,"root":hex(&rroot.bytes()),"errors":format!("{:?}",replayed.errors),
            "observations_equal":comparable(&shown)==comparable(&rshown),"events_consumed":replay_check.is_ok(),
            "cost":replayed.cost.value,"ledger_booked":rbooked,"deployer_available_before":ravailable_before,"deployer_available_after":rmeter.available(&owner),
            "named_wallet_availability":rshown.as_array().unwrap().iter().filter(|r| !r["wallet_available"].is_null()).map(|r|json!({"name":r["name"],"channel_hash":r["channel_hash"],"available":r["wallet_available"]})).collect::<Vec<_>>()}}));
        if !matched{return;}
        prev=root;
    }
}
