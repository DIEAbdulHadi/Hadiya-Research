// Usage: gidec < cases.jsonl > out.jsonl   (the `ignore` crate from ripgrep, Gitignore matcher)
// Same rule as the other harnesses: parents first, then the path itself.
use ignore::gitignore::GitignoreBuilder;
use serde_json::{json, Value};
use std::io::{BufRead, Write};

fn main() {
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        let c: Value = serde_json::from_str(&line).unwrap();
        let id = c["id"].clone();
        let res = std::panic::catch_unwind(|| -> Result<Vec<bool>, String> {
            let mut b = GitignoreBuilder::new("/r");
            for l in c["lines"].as_array().unwrap() {
                // A bad glob is reported per line; git skips such a line, so do the same and go on.
                let _ = b.add_line(None, l.as_str().unwrap());
            }
            let gi = b.build().map_err(|e| e.to_string())?;
            let ign = |p: &str, d: bool| gi.matched(std::path::Path::new("/r").join(p), d).is_ignore();
            Ok(c["paths"].as_array().unwrap().iter().map(|e| {
                let p = e["p"].as_str().unwrap();
                let d = e["dir"].as_bool().unwrap();
                let parts: Vec<&str> = p.split('/').collect();
                (1..parts.len()).any(|k| ign(&parts[..k].join("/"), true)) || ign(p, d)
            }).collect())
        });
        let r = match res {
            Ok(Ok(v)) => json!({"id": id, "ignored": v}),
            Ok(Err(e)) => json!({"id": id, "error": e}),
            Err(_) => json!({"id": id, "error": "panic"}),
        };
        writeln!(out, "{}", r).unwrap();
    }
}
