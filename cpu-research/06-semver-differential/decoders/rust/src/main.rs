// Usage: svdec < in.jsonl > out.jsonl   (Rust semver crate; precedence via cmp_precedence)
use std::io::{BufRead, Write};

fn ids(s: &str) -> Vec<String> {
    if s.is_empty() { vec![] } else { s.split('.').map(|x| x.to_string()).collect() }
}

fn main() {
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        let o: serde_json::Value = serde_json::from_str(&line).unwrap();
        let id = o["id"].clone();
        let r = if o["op"] == "parse" {
            match semver::Version::parse(o["v"].as_str().unwrap_or("")) {
                Ok(v) => serde_json::json!({"id": id, "ok": true, "norm": [v.major.to_string(), v.minor.to_string(), v.patch.to_string(), ids(v.pre.as_str()), ids(v.build.as_str())]}),
                Err(_) => serde_json::json!({"id": id, "ok": false}),
            }
        } else {
            let a = semver::Version::parse(o["a"].as_str().unwrap_or(""));
            let b = semver::Version::parse(o["b"].as_str().unwrap_or(""));
            match (a, b) {
                (Ok(a), Ok(b)) => serde_json::json!({"id": id, "c": a.cmp_precedence(&b) as i32}),
                _ => serde_json::json!({"id": id, "c": null}),
            }
        };
        writeln!(out, "{}", r).unwrap();
    }
}
