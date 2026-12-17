// Parse each CSV file (path per line on stdin) with the Rust csv crate (no headers, flexible record lengths).
use std::io::{self, BufRead, Write};
fn one(f: &str) -> Result<Vec<Vec<String>>, String> {
    let b = std::fs::read(f).map_err(|e| e.to_string())?;
    let mut r = csv::ReaderBuilder::new().has_headers(false).flexible(true).from_reader(&b[..]);
    let mut rows = vec![];
    for rec in r.records() {
        let rec = rec.map_err(|e| e.to_string())?;
        rows.push(rec.iter().map(|s| s.to_string()).collect());
    }
    Ok(rows)
}
fn main() {
    let stdin = io::stdin(); let mut out = io::BufWriter::new(io::stdout());
    for line in stdin.lock().lines() {
        let f = line.unwrap(); if f.is_empty() { continue; }
        let res = std::panic::catch_unwind(|| one(&f));
        let v = match res {
            Ok(Ok(rows)) => serde_json::json!({"f": f, "ok": true, "v": rows}),
            Ok(Err(e)) => serde_json::json!({"f": f, "ok": false, "e": e}),
            Err(_) => serde_json::json!({"f": f, "ok": false, "e": "CRASH panic"}),
        };
        writeln!(out, "{}", v).unwrap();
    }
}
