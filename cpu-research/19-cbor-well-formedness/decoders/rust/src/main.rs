// Decode each case with ciborium (Value, from a byte slice; then check for trailing bytes) or minicbor
// (validate one item with Decoder::skip, then check for trailing bytes). Usage: cbordec ciborium|minicbor
use std::io::{self, BufRead, Write};
fn one(which: &str, b: &[u8]) -> Result<String, String> {
    match which {
        "ciborium" => {
            let mut r = b;
            let v: ciborium::value::Value = ciborium::de::from_reader(&mut r).map_err(|e| e.to_string())?;
            if !r.is_empty() { return Err(format!("{} trailing bytes", r.len())); }
            Ok(format!("{:?}", v).chars().take(120).collect())
        }
        _ => {
            let mut d = minicbor::Decoder::new(b);
            d.skip().map_err(|e| e.to_string())?;
            if d.position() != b.len() { return Err(format!("{} trailing bytes", b.len() - d.position())); }
            Ok("well-formed".into())
        }
    }
}
fn main() {
    let which = std::env::args().nth(1).unwrap();
    let mut out = io::BufWriter::new(io::stdout());
    for (i, line) in io::stdin().lock().lines().enumerate() {
        let c: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let b = hex::decode(c["hex"].as_str().unwrap()).unwrap();
        let w = which.clone();
        let r = std::panic::catch_unwind(move || one(&w, &b));
        let v = match r { Ok(Ok(s)) => serde_json::json!({"i": i, "ok": true, "v": s}), Ok(Err(e)) => serde_json::json!({"i": i, "ok": false, "e": e}), Err(_) => serde_json::json!({"i": i, "ok": false, "e": "CRASH panic"}) };
        writeln!(out, "{}", v).unwrap();
    }
}
