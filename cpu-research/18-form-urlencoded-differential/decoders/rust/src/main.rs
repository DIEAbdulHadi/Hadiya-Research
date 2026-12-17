// Parse each query string with the form_urlencoded crate (the one rust-url and serde_urlencoded use).
use std::io::{self, BufRead, Write};
fn main() {
    let mut out = io::BufWriter::new(io::stdout());
    for (i, line) in io::stdin().lock().lines().enumerate() {
        let c: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let q = c["q"].as_str().unwrap().to_string();
        let r = std::panic::catch_unwind(|| form_urlencoded::parse(q.as_bytes()).map(|(a, b)| vec![a.into_owned(), b.into_owned()]).collect::<Vec<_>>());
        let v = match r { Ok(p) => serde_json::json!({"i": i, "ok": true, "pairs": p}), Err(_) => serde_json::json!({"i": i, "ok": false, "e": "CRASH panic"}) };
        writeln!(out, "{}", v).unwrap();
    }
}
