// External native application harness, linked to the unchanged locked runtime.
// Synthetic identities/funding; no network or host/Casper authority.
use crypto::rust::{hash::blake2b512_random::Blake2b512Random, public_key::PublicKey};
use models::rhoapi::{
    g_unforgeable::UnfInstance, BindPattern, GDeployerId, GUnforgeable, ListParWithRandom, Par,
    TaggedContinuation,
};
use prost::Message;
use rholang::rust::interpreter::{
    accounting::{
        costs::Cost,
        membrane::{Funding, MembraneMeter},
        rev_stack::{seal::SealRecord, RevAmount, WalletOwner},
    },
    external_services::ExternalServices,
    matcher::r#match::Matcher,
    rho_runtime::{create_replay_rho_runtime, create_rho_runtime, RhoRuntime, RhoRuntimeImpl},
    rho_type::{RhoBoolean, RhoByteArray, RhoList, RhoNumber, RhoString, RhoTuple2},
    system_processes::DeployData,
    test_utils::resources::replay_charged,
};
use rspace_plus_plus::rspace::{
    rspace::RSpace,
    shared::{
        in_mem_store_manager::InMemoryStoreManager, key_value_store_manager::KeyValueStoreManager,
    },
    trace::event::{Event, IOEvent},
};
use serde_json::{json, Value};
use std::{collections::HashMap, fs, path::Path, sync::Arc};

const ALICE: [u8; 65] = [4; 65];
const PHLO: i64 = 100_000_000;
const FUND: u64 = 1_000_000_000;
// Explicit finite laboratory ceiling, not production funding or a runtime override.
const MAX_LAB_FUND: u64 = 20_000_000_000;
struct LabFunding {
    wallet_funds: u64,
    guard_funds: u64,
    all_wallets: bool,
}
impl Funding for LabFunding {
    fn gates(&self, _: &SealRecord) -> bool {
        true
    }
    fn limit(&self, wallet: &WalletOwner) -> RevAmount {
        if self.all_wallets || matches!(wallet, WalletOwner::Unforgeable(_)) {
            self.guard_funds
        } else {
            self.wallet_funds
        }
    }
}
fn env() -> HashMap<String, Par> {
    let id = Par {
        unforgeables: vec![GUnforgeable {
            unf_instance: Some(UnfInstance::GDeployerIdBody(GDeployerId {
                public_key: ALICE.to_vec(),
            })),
        }],
        ..Par::default()
    };
    HashMap::from([("rho:system:deployerId".into(), id)])
}
fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}
fn initial() -> Cost {
    Cost::create(PHLO, "p3r1meter lab")
}
fn rand(seed: u8) -> Blake2b512Random {
    Blake2b512Random::create_from_bytes(&[seed; 32])
}
async fn prepare(
    runtime: &RhoRuntimeImpl,
    seed: u8,
    replay: bool,
    wallet_funds: u64,
    guard_funds: u64,
    all_wallets: bool,
) -> Arc<MembraneMeter> {
    runtime
        .set_deploy_data(DeployData {
            timestamp: 1,
            deployer_id: PublicKey::from_bytes(&ALICE),
            deploy_id: vec![seed],
            cosigners: vec![],
            phlo_price: 1,
            phlo_limit: PHLO as u64,
        })
        .await;
    let meter = if replay {
        MembraneMeter::replay(Arc::new(LabFunding {
            wallet_funds,
            guard_funds,
            all_wallets,
        }))
    } else {
        MembraneMeter::play(Arc::new(LabFunding {
            wallet_funds,
            guard_funds,
            all_wallets,
        }))
    };
    runtime.set_funding(Some(meter.clone()));
    runtime.cost.charge_storage_left_in_space();
    meter
}
fn ground(p: &Par) -> Value {
    if let Some(xs) = RhoList::unapply(p) {
        json!(xs.iter().map(ground).collect::<Vec<_>>())
    } else if let Some(b) = RhoBoolean::unapply(p) {
        json!(b)
    } else if let Some(n) = RhoNumber::unapply(p) {
        json!(n)
    } else if let Some(s) = RhoString::unapply(p) {
        json!(s)
    } else {
        panic!("unexpected observation type: {p:?}")
    }
}
async fn observe(
    runtime: &RhoRuntimeImpl,
    channel: &str,
    install: bool,
    indexed: bool,
) -> (Vec<Value>, Vec<usize>) {
    let mut entries: Vec<(Value, usize)> = runtime
        .get_data(&RhoString::create_par(channel.to_owned()))
        .await
        .iter()
        .map(|datum| {
            assert_eq!(datum.a.pars.len(), 1, "one datum payload expected");
            let p = &datum.a.pars[0];
            let v = if install {
                let (ok, detail) = RhoTuple2::unapply(p).expect("installation response tuple");
                if RhoBoolean::unapply(&ok).expect("installation result boolean") {
                    let hash = RhoByteArray::unapply(&detail).expect("accepted digest");
                    assert_eq!(hash.len(), 32);
                    json!({"accepted":hex(&hash)})
                } else {
                    json!({"refused": RhoString::unapply(&detail).expect("refusal reason")})
                }
            } else {
                ground(p)
            };
            (v, p.encoded_len())
        })
        .collect();
    // Only acquisition observations with explicit source index are sorted.
    // This is not an order claim about the reducer.
    if indexed {
        entries.sort_by_key(|(v, _)| v[0].as_i64().expect("source index"));
    }
    entries.into_iter().unzip()
}
fn assert_expected(obs: &[Value], expected: &Value, install: bool) {
    if install && expected == "accepted" {
        assert!(
            obs.len() == 1 && obs[0]["accepted"].is_string(),
            "install expected accepted, got {obs:?}"
        );
    } else if expected.is_null() {
        assert!(obs.is_empty(), "expected no observation: {obs:?}");
    } else {
        assert_eq!(obs, &[expected.clone()], "independent expected observation");
    }
}
fn text<'a>(value: &'a Value, key: &str) -> &'a str {
    value[key]
        .as_str()
        .unwrap_or_else(|| panic!("required string {key}"))
}
fn main() {
    let args: Vec<_> = std::env::args().collect();
    assert_eq!(args.len(), 2, "usage: p3-native scenario.json");
    let path = Path::new(&args[1]);
    let scenario: Value =
        serde_json::from_slice(&fs::read(path).expect("scenario bytes")).expect("scenario JSON");
    tokio::runtime::Builder::new_multi_thread()
        .worker_threads(2)
        .enable_all()
        .build()
        .unwrap()
        .block_on(run(path.parent().unwrap(), scenario));
}
async fn run(dir: &Path, scenario: Value) {
    let mut kvm = InMemoryStoreManager::new();
    let stores = kvm.r_space_stores().await.expect("in-memory stores");
    type Space = RSpace<Par, BindPattern, ListParWithRandom, TaggedContinuation>;
    let (space, _) =
        Space::create_with_replay(stores.clone(), Arc::new(Box::new(Matcher))).unwrap();
    let (_, replay) = Space::create_with_replay(stores, Arc::new(Box::new(Matcher))).unwrap();
    let mut play = create_rho_runtime(
        space,
        Arc::new(HashMap::new()),
        true,
        &mut vec![],
        ExternalServices::noop(),
    )
    .await
    .unwrap();
    let mut follower = create_replay_rho_runtime(
        replay,
        Arc::new(HashMap::new()),
        true,
        &mut vec![],
        ExternalServices::noop(),
    )
    .await
    .unwrap();
    play.set_seal_records(true);
    follower.set_seal_records(true);
    let mut prev = play.create_checkpoint().await.root;
    follower.reset(&prev).await.unwrap();
    let steps = scenario["steps"].as_array().expect("steps");
    assert!((1..=255).contains(&steps.len()), "bounded seeds");
    println!(
        "{}",
        json!({"scenario":scenario["label"],"topology":"one process, in-memory play plus replay, two worker threads, synthetic laboratory funding","initial_root":hex(&prev.bytes())})
    );
    for (idx, step) in steps.iter().enumerate() {
        let seed = (idx + 1) as u8;
        let body = fs::read_to_string(dir.join(text(step, "path"))).expect("step source");
        let mut specs: Vec<(String, Value, bool, bool)> = vec![];
        if let Some(extra) = step["observations"].as_array() {
            for o in extra {
                specs.push((
                    text(o, "channel").to_string(),
                    o["expect"].clone(),
                    o["indexed"].as_bool().unwrap_or(false),
                    true,
                ));
            }
        } else {
            specs.push((
                text(step, "observation").to_string(),
                step["expect"].clone(),
                false,
                false,
            ));
        }
        let obs = &specs[0].0;
        // These values are encoded as JSON string literals, compatible with ordinary rho strings.
        let install = step.get("install").is_some();
        let source = if install {
            let name = serde_json::to_string(&step["install"]).unwrap();
            let out = serde_json::to_string(obs).unwrap();
            format!(
                r#"new install(`rho:f1r3lang:theory:install`), ack in {{ install!({name}, "{}".hexToBytes(), *ack) | for (@r <- ack) {{ @{out}!(r) }} }}"#,
                hex(body.as_bytes())
            )
        } else {
            body.clone()
        };
        assert!(
            step.get("expect").is_some() || step.get("observations").is_some(),
            "explicit expected observation required"
        );
        for (ch, _, _, _) in &specs {
            if step["snapshot_observations"]
                .as_array()
                .is_some_and(|xs| xs.iter().any(|x| x.as_str() == Some(ch)))
            {
                continue;
            }
            assert!(
                play.get_data(&RhoString::create_par(ch.clone()))
                    .await
                    .is_empty(),
                "observation channel must be fresh: {ch}"
            );
        }
        let wallet_funds = step["lab_wallet_funds"].as_u64().or_else(|| scenario["lab_wallet_funds"].as_u64()).unwrap_or(FUND);
        assert!(wallet_funds <= MAX_LAB_FUND, "bounded lab wallet funding");
        let guard_funds = step["guard_funds"].as_u64().unwrap_or(wallet_funds);
        assert!(guard_funds <= MAX_LAB_FUND, "bounded lab guard funding");
        let all_wallets = step["all_wallet_funds"].as_bool().unwrap_or(false);
        let meter = prepare(&play, seed, false, wallet_funds, guard_funds, all_wallets).await;
        let deployer_wallet = WalletOwner::from_deployer_id(&ALICE).expect("lab deployer wallet");
        let deployer_available_before = meter.available(&deployer_wallet);
        let result = play
            .evaluate(&source, initial(), env(), rand(seed))
            .await
            .expect("play evaluates");
        let log = play.take_event_log().await;
        let comms = log.iter().filter(|e| matches!(e, Event::Comm(_))).count();
        let guards: Vec<_> = log
            .iter()
            .flat_map(|e| match e {
                Event::IoEvent(IOEvent::Produce(p)) => p.guard_charges.clone(),
                Event::IoEvent(IOEvent::Consume(c)) => c.guard_charges.clone(),
                _ => vec![],
            })
            .collect();
        let pw = play.cost.comm_ledger().take_work();
        let booked: u64 = pw.values().sum();
        let mut shown = vec![];
        for (ch, _, indexed, _) in &specs {
            shown.push(observe(&play, ch, install, *indexed).await);
        }
        println!(
            "{}",
            json!({"step":idx+1,"evaluation_errors":format!("{:?}",result.errors),
            "channels":specs.iter().map(|(ch,_,_,_)|ch).collect::<Vec<_>>(),
            "observed_values_and_par_bytes":shown,"expected_specs":specs})
        );
        if let Some(hashes) = step["inspect_hot_hashes"].as_array() {
            let mut rows = Vec::new();
            for (channels, row) in play.get_hot_changes().await {
                let actual: Vec<_> = channels
                    .iter()
                    .map(|ch| {
                        hex(
                            &rspace_plus_plus::rspace::hashing::stable_hash_provider::hash(ch)
                                .bytes(),
                        )
                    })
                    .collect();
                if actual
                    .iter()
                    .any(|h| hashes.iter().any(|wanted| wanted.as_str() == Some(h)))
                {
                    rows.push(json!({"channel_hashes":actual,"data":row.data.iter().map(|d|
                        json!({"source":format!("{:?}",d.source),"pars":format!("{:?}",d.a.pars),"arity":d.a.pars.len()})).collect::<Vec<_>>(),
                        "waiting":row.wks.iter().map(|w|json!({"source":format!("{:?}",w.source),"patterns":format!("{:?}",w.patterns)})).collect::<Vec<_>>()}));
                }
            }
            println!("{}", json!({"step":idx+1,"read_only_hot_rows":rows}));
        }
        let root = play.create_checkpoint().await.root;
        println!(
            "{}",
            json!({"step":idx+1,"path":step["path"],
            "source_bytes":source.len(),"input_bytes":body.len(),"observed":shown,
            "pre_root":hex(&prev.bytes()),"post_root":hex(&root.bytes()),"comm_count":comms,
            "log_count":log.len(),"cost":result.cost.value,"ledger_booked":booked,
            "lab_wallet_funds":wallet_funds,"deployer_available_before":deployer_available_before,"deployer_available_after":meter.available(&deployer_wallet),"guard_funds":guard_funds,"all_wallet_funds":all_wallets,"guard_charges":format!("{guards:?}"),"actual_log":format!("{log:?}")})
        );
        assert!(result.errors.is_empty(), "play errors: {:?}", result.errors);
        let replay_meter = prepare(&follower, seed, true, wallet_funds, guard_funds, all_wallets).await;
        let replayed = replay_charged(&mut follower, log, &source, initial(), env(), rand(seed))
            .await
            .expect("replay evaluates");
        follower
            .check_replay_data()
            .await
            .expect("all recorded COMM/events consumed");
        assert!(
            replayed.errors.is_empty(),
            "replay errors: {:?}",
            replayed.errors
        );
        let rw = follower.cost.comm_ledger().take_work();
        let rbooked: u64 = rw.values().sum();
        let mut rshown = vec![];
        for (ch, _, indexed, _) in &specs {
            rshown.push(observe(&follower, ch, install, *indexed).await);
        }
        let rroot = follower.create_checkpoint().await.root;
        assert_eq!(root, rroot, "same post-state root");
        assert_eq!(shown, rshown, "same observed output");
        assert_eq!(
            result.cost.value as i128 + booked as i128,
            replayed.cost.value as i128 + rbooked as i128,
            "same total phlo including booked work"
        );
        println!(
            "{}",
            json!({"step":idx+1,"replay":"same root, observations, total phlo; recorded events consumed","root":hex(&rroot.bytes()),"observed":rshown,"cost":replayed.cost.value,"ledger_booked":rbooked,"deployer_available_after":replay_meter.available(&deployer_wallet)})
        );
        if let Some(n) = step["min_comms"].as_u64() {
            assert!(comms as u64 >= n, "COMM count");
        }
        if let Some(n) = step["exact_comms"].as_u64() {
            assert_eq!(comms as u64, n, "exact COMM count");
        }
        if let Some(expected) = step.get("nonstarved_guards").and_then(Value::as_u64) {
            assert_eq!(guards.len() as u64, expected, "guard record count");
            assert!(guards.iter().all(|g| !g.starved), "guard budget starvation");
        }
        if let Some(n) = step["min_guard_records"].as_u64() {
            assert!(guards.len() as u64 >= n, "guard charge count");
        }
        if let Some(n) = step["starved_guards"].as_u64() {
            assert_eq!(
                guards.iter().filter(|g| g.starved).count() as u64,
                n,
                "guard starvation evidence"
            );
        }
        for ((values, _), (_, expected, _, plural)) in shown.iter().zip(&specs) {
            if *plural {
                assert_eq!(json!(values), *expected, "independent observation array");
            } else {
                assert_expected(values, expected, install);
            }
        }
        prev = root;
    }
    println!("{}", json!({"result":"PASS","scope":scenario["label"]}));
}
