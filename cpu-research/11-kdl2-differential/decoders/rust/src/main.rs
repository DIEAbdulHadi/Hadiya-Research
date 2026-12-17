// Batch KDL 2.0 decoder (kdl-rs) for differential testing: paths on stdin, one JSON line per file.
use kdl::{KdlDocument, KdlNode, KdlValue};
use serde_json::{json, Value};
use std::io::{self, BufRead, Write};

fn num_f(f: f64) -> String {
    if f.is_nan() { "nan".into() } else if f.is_infinite() { if f > 0.0 { "inf".into() } else { "-inf".into() } } else { format!("{:?}", f) }
}
fn val(v: &KdlValue, tag: Option<String>) -> Value {
    match v {
        KdlValue::String(s) => json!({"t": tag, "k": "s", "v": s}),
        KdlValue::Integer(i) => json!({"t": tag, "k": "n", "v": i.to_string()}),
        KdlValue::Float(f) => json!({"t": tag, "k": "n", "v": num_f(*f)}),
        KdlValue::Bool(b) => json!({"t": tag, "k": "b", "v": b}),
        KdlValue::Null => json!({"t": tag, "k": "z", "v": null}),
    }
}
fn node(n: &KdlNode) -> Value {
    let mut a = vec![]; let mut p = vec![];
    for e in n.entries() {
        let v = val(e.value(), e.ty().map(|t| t.value().to_string()));
        match e.name() { None => a.push(v), Some(k) => p.push(json!([k.value(), v])) }
    }
    let c: Vec<Value> = n.children().map(|d| d.nodes().iter().map(node).collect()).unwrap_or_default();
    json!({"t": n.ty().map(|t| t.value().to_string()), "n": n.name().value(), "a": a, "p": p, "c": c})
}
fn main() {
    let stdin = io::stdin(); let mut out = io::BufWriter::new(io::stdout());
    for line in stdin.lock().lines() {
        let path = line.unwrap(); if path.is_empty() { continue; }
        let bytes = std::fs::read(&path).unwrap();
        let rec = match String::from_utf8(bytes) {
            Err(_) => json!({"f": path, "ok": false, "e": "not UTF-8"}),
            Ok(text) => {
                let r = std::panic::catch_unwind(|| KdlDocument::parse_v2(&text).map(|d| d.nodes().iter().map(node).collect::<Vec<_>>()));
                match r {
                    Ok(Ok(v)) => json!({"f": path, "ok": true, "v": v}),
                    Ok(Err(e)) => json!({"f": path, "ok": false, "e": format!("{}", e).chars().take(300).collect::<String>()}),
                    Err(_) => json!({"f": path, "ok": false, "e": "CRASH panic", "panic": true}),
                }
            }
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
