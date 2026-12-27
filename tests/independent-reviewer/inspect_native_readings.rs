// Read-only external native API check against the exact already linked libraries.
// This is not the install system process, guard execution, or a filled-hole trace.
use rholang::rust::interpreter::f1r3lang_ddl::{
    parse_theory, parse_module, elaborate_module, theory_install_outcome,
    stored_theory_image, category, parse_term_template_readings_of, RuntimeTemplatePiece,
};
use rholang::rust::interpreter::f1r3lang_oslf::stored_theory_logic;
fn hex(a: &[u8])->String {a.iter().map(|n|format!("{n:02x}")).collect()}
fn main(){
    let args:Vec<_>=std::env::args().collect();
    assert_eq!(args.len(),2);
    let dir=std::path::Path::new(&args[1]);
    let t=std::fs::read_to_string(dir.join("theories/CProofSlice.theory")).unwrap();
    let m=std::fs::read_to_string(dir.join("theories/CComponents.module")).unwrap();
    parse_theory(&t).expect("standalone parse");
    parse_module(&m).expect("module parse");
    elaborate_module("CComponents.module",&[("CComponents.module",&m)]).expect("module elaboration");
    let stored=theory_install_outcome("CProofSlice",t.as_bytes()).expect("standalone node admission");
    println!("direct API digest {}; theory bytes {}",hex(&stored.hash),t.len());
    assert_eq!(hex(&stored.hash),"5c59e26aaf0e307512fc8c5f950827163e3a9ab6a5a18e82903b491c4dc44702");
    let im=stored_theory_image(&stored).expect("stored runtime parser image");
    for (file,sort) in [("records.tsv","Rec"),("native-cases.tsv","NMachine")] {
        let cat=category(&im,sort).expect("sort");
        let mut n=0;
        for row in std::fs::read_to_string(dir.join("tests/dev1").join(file)).unwrap().lines() {
            let cols=row.split('\t').collect::<Vec<_>>();
            let body=cols.last().unwrap();
            let readings=parse_term_template_readings_of(&im,cat,
                &[RuntimeTemplatePiece::Text(body.to_string())],&[],body.len())
                .unwrap_or_else(|e|panic!("{}: {e}",cols[0]));
            assert_eq!(readings.len(),1,"{}",cols[0]);
            println!("{file} {} bytes={} readings={}",cols[0],body.len(),readings.len());
            n+=1;
        }
        println!("{file} total={n} single readings");
    }
    let logic=stored_theory_logic(&stored).expect("generated node image");
    assert_eq!(logic.image.rules.len(),4);
    println!("native generated rule count={} logic_digest={}",logic.image.rules.len(),hex(&logic.digest));
}
