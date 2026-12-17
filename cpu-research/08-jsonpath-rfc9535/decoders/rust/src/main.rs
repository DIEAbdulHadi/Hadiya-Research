// Usage: jpdec serde_json_path|jsonpath-rust < in.jsonl > out.jsonl
use std::io::{BufRead, Write};
use serde_json::Value;

fn main() {
    let which = std::env::args().nth(1).expect("library");
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        let o: Value = serde_json::from_str(&line).unwrap();
        let q = o["q"].as_str().unwrap_or("").to_string();
        let doc = o["doc"].clone();
        let id = o["id"].clone();
        let res = std::panic::catch_unwind(|| -> Result<Vec<Value>, String> {
            if which == "serde_json_path" {
                let p = serde_json_path::JsonPath::parse(&q).map_err(|e| e.to_string())?;
                Ok(p.query(&doc).all().into_iter().cloned().collect())
            } else {
                use jsonpath_rust::JsonPath;
                let v: Vec<&Value> = doc.query(&q).map_err(|e| e.to_string())?;
                Ok(v.into_iter().cloned().collect())
            }
        });
        let r = match res {
            Ok(Ok(v)) => serde_json::json!({"id": id, "values": v}),
            Ok(Err(e)) => serde_json::json!({"id": id, "invalid": true, "msg": e.chars().take(100).collect::<String>()}),
            Err(_) => serde_json::json!({"id": id, "err": "panic"}),
        };
        writeln!(out, "{}", r).unwrap();
    }
}
