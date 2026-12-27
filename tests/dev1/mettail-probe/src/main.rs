// Standalone pinned MettaIL, not a node install, NodeEngine, RSpace, or phlo.
use mettail_elab::resolve::{MemResolver, ModuleRef};
use mettail_grammar_core::{DynamicValue, GrammarCoreV1, RuntimeTemplatePiece};
use mettail_oslf_image::{
    generate, sort_condition, Cause, Checker, Comparator, Condition, CostSchedule,
    LogicDeclaration, Sort, SyntacticEngine, Term, Verdict,
};
use std::{fs, path::PathBuf};

struct Units;
fn nodes(term: &Term) -> u64 {
    match term {
        Term::Apply(_, a) => 1 + a.iter().map(nodes).sum::<u64>(),
        _ => 1,
    }
}
impl CostSchedule for Units {
    fn boolean_and(&self) -> u64 { 2 }
    fn boolean_or(&self) -> u64 { 2 }
    fn match_steps(&self,n:u64)->u64 { n }
    fn substitution(&self,t:&Term)->u64 { nodes(t) }
    fn comparison(&self,_:Comparator,_:&Term,_:&Term)->u64 { 0 }
}
fn from_dynamic(core:&GrammarCoreV1,v:&DynamicValue)->Term {
    match v {
        DynamicValue::Term(t) => {
            let label=core.productions.iter().find(|p|p.constructor==t.constructor)
                .expect("actual parsed constructor").label.clone();
            Term::Apply(label,t.fields.iter().map(|x|from_dynamic(core,x)).collect())
        }
        _ => panic!("unexpected non-constructor native machine field: {v:?}"),
    }
}
fn hex(b:[u8;32])->String { b.iter().map(|x|format!("{x:02x}")).collect() }
fn main() {
    let root=PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("../../..");
    let src=fs::read_to_string(root.join("theories/CProofSlice.theory")).unwrap();
    let m=fs::read_to_string(root.join("theories/CComponents.module")).unwrap();
    let e=mettail_elab::elaborate_theory_language(&src).expect("DDL standalone elaboration");
    let resolver=MemResolver::new().with("CComponents.module",&m);
    let r=ModuleRef::parse("CComponents.module").expect("module ref");
    let modp=mettail_elab::elaborate(&r,&resolver).expect("module elaboration");
    println!("DDL elaborated; module types={} terms={} rewrites={}",modp.types.len(),modp.terms.len(),modp.rewrites.len());
    let grammar=&e.grammar_core;
    let built=mettail_lalr::build(grammar).expect("native LALR admission table");
    println!("LALR counts {:?}",built.counts);
    let image=generate(&e.canonical_value,&LogicDeclaration::default()).expect("OSLF generation");
    println!("theory commitment={} image digest={} rules={} schemata={} report={:?}",
        hex(image.theory_commitment),hex(image.digest()),image.rules.len(),image.schemata.len(),image.report);
    assert_eq!(image.rules.len(),4);
    assert!(image.report.unrecognised_conditional_rules.is_empty());
    let mut f=Condition::pattern("(NComplete (NH0) (NB0) (KCtorBCD) (NB1) (NC1) (ND1))").expect("terminal pattern");
    for _ in 0..4 { f=Condition::tau(f); }
    let sorted=sort_condition(&image,&[],&f,&Sort::Named("NMachine".into())).expect("sorted operational condition");
    let checker=Checker{schedule:&Units,engine:&SyntacticEngine};
    let sort=|name:&str|grammar.categories.iter().find(|c|c.name==name).expect("sort").id;
    let native_sort=sort("NMachine");
    let rec_sort=sort("Rec");
    let mut nr=0;
    for line in fs::read_to_string(root.join("tests/dev1/records.tsv")).unwrap().lines() {
        let (id,body)=line.split_once('\t').expect("record row");
        assert!(body.len()<=256);
        mettail_lalr_driver::parse_template(&built.table,grammar,rec_sort,&[RuntimeTemplatePiece::Text(body.to_owned())],&[])
            .unwrap_or_else(|e|panic!("record {id} native driver refusal {e:?}"));
        nr+=1;
    }
    println!("literal records parsed by pinned LALR driver={nr} (not node WPDA readings or proof validity)");
    let mut successes=0;
    for row in fs::read_to_string(root.join("tests/dev1/native-cases.tsv")).unwrap().lines() {
        let a:Vec<&str>=row.split('\t').collect();
        assert_eq!(a.len(),3); assert!(a[2].len()<=256);
        let parsed=mettail_lalr_driver::parse_template(&built.table,grammar,native_sort,&[RuntimeTemplatePiece::Text(a[2].to_owned())],&[])
            .unwrap_or_else(|e|panic!("{} native literal parse: {e:?}",a[0]));
        assert!(parsed.literals.is_empty());
        let subject=from_dynamic(grammar,&parsed.term);
        let (v,cost)=checker.check(&image,&sorted,&subject,&[],100_000);
        println!("{} bytes={} expected={} observed={v:?} synthetic_units={cost}",a[0],a[2].len(),a[1]);
        let expected=match a[1]{"Holds"=>Verdict::Holds,"DoesNotHold"=>Verdict::DoesNotHold,_=>panic!("bad expectation")};
        assert_eq!(v,expected,"{}",a[0]);
        if a[0]=="BCD-positive" {
            let (short,c)=checker.check(&image,&sorted,&subject,&[],0);
            println!("zero budget observed={short:?} synthetic_units={c}");
            assert_eq!(short,Verdict::Undecided(Cause::Budget));
        }
        successes+=1;
    }
    println!("PASS {successes} native MettaIL literal/OSLF verdicts; no node admission/replay claim");
}
