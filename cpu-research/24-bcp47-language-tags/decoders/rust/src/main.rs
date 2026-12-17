// Parse each tag (cases.jl on stdin, {"s"}) with the Rust language-tags crate (argv[1]="language-tags"):
// LanguageTag::parse checks well-formedness; .validate() checks validity against the crate's built-in registry.
// Prints {"i","wf":bool,"valid":bool,"canon":string} or {"i","wf":false,"e":...}.
use std::io::{BufRead, Write};
fn main() {
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for (i, line) in stdin.lock().lines().enumerate() {
        let v: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let s = v["s"].as_str().unwrap();
        let rec = match language_tags::LanguageTag::parse(s) {
            Ok(t) => serde_json::json!({"i": i, "wf": true, "valid": t.validate().is_ok(), "canon": t.to_string()}),
            Err(e) => serde_json::json!({"i": i, "wf": false, "e": e.to_string()}),
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
