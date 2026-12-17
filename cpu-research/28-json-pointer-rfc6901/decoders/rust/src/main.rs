use std::io::{self, BufRead, Write};
use serde_json::Value;
fn main() {
    let stdin = io::stdin();
    let out = io::stdout(); let mut out = out.lock();
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        let c: Value = serde_json::from_str(&line).unwrap();
        let f = c["f"].as_str().unwrap();
        let doc = &c["doc"];
        let ptr = c["ptr"].as_str().unwrap();
        let res = doc.pointer(ptr);
        let rec = match res {
            Some(v) => serde_json::json!({"f": f, "ok": true, "v": v}),
            None => serde_json::json!({"f": f, "ok": false, "e": "none"}),
        };
        writeln!(out, "{}", serde_json::to_string(&rec).unwrap()).unwrap();
    }
}
