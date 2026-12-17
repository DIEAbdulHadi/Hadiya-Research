// Apply each case file ({"doc": ..., "patch": [...]}) with the json-patch crate; one JSON line per file.
use std::io::{self, BufRead, Write};
fn one(path: &str) -> serde_json::Value {
    let r = std::panic::catch_unwind(|| -> Result<serde_json::Value, String> {
        let raw = std::fs::read_to_string(path).map_err(|e| e.to_string())?;
        let c: serde_json::Value = serde_json::from_str(&raw).map_err(|e| e.to_string())?;
        let mut doc = c["doc"].clone();
        let p: json_patch::Patch = serde_json::from_value(c["patch"].clone()).map_err(|e| e.to_string())?;
        json_patch::patch(&mut doc, &p).map_err(|e| e.to_string())?;
        Ok(doc)
    });
    match r {
        Ok(Ok(v)) => serde_json::json!({"f": path, "ok": true, "v": v}),
        Ok(Err(e)) => serde_json::json!({"f": path, "ok": false, "e": e}),
        Err(_) => serde_json::json!({"f": path, "ok": false, "e": "CRASH panic", "panic": true}),
    }
}
fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    let out = io::stdout(); let mut out = out.lock();
    for line in io::stdin().lock().lines() {
        let line = line.unwrap(); if line.is_empty() { continue; }
        writeln!(out, "{}", one(&line)).unwrap();
    }
}
