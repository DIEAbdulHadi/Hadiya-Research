// Write each table with the Rust csv crate's Writer (defaults: LF, quote as needed).
use std::io::{self, BufRead, Write};
fn one(f: &str) -> Result<String, String> {
    let rows: Vec<Vec<String>> = serde_json::from_slice(&std::fs::read(f).map_err(|e| e.to_string())?).map_err(|e| e.to_string())?;
    let mut w = csv::WriterBuilder::new().flexible(true).from_writer(vec![]);
    for r in &rows { w.write_record(r).map_err(|e| e.to_string())?; }
    String::from_utf8(w.into_inner().map_err(|e| e.to_string())?).map_err(|e| e.to_string())
}
fn main() {
    let mut out = io::BufWriter::new(io::stdout());
    for line in io::stdin().lock().lines() {
        let f = line.unwrap(); if f.is_empty() { continue; }
        let v = match one(&f) { Ok(t) => serde_json::json!({"f": f, "ok": true, "t": t}), Err(e) => serde_json::json!({"f": f, "ok": false, "e": e}) };
        writeln!(out, "{}", v).unwrap();
    }
}
