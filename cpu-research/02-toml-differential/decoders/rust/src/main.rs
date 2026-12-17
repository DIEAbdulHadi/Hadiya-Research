// Batch TOML decoder for differential testing. Reads file paths on stdin,
// writes one JSON line per file: {"f":path,"ok":true,"v":tagged} or ok:false.
use serde_json::{json, Map, Value as J};
use std::io::{self, BufRead, Write};
use toml::Value;

fn tag(v: &Value) -> J {
    match v {
        Value::String(s) => json!({"type":"string","value":s}),
        Value::Integer(i) => json!({"type":"integer","value":i.to_string()}),
        Value::Float(f) => json!({"type":"float","value":
            if f.is_nan() {"nan".to_string()} else if f.is_infinite() {(if *f>0.0 {"inf"} else {"-inf"}).to_string()} else {format!("{:?}", f)}}),
        Value::Boolean(b) => json!({"type":"bool","value":b.to_string()}),
        Value::Datetime(d) => {
            let t = match (d.date.is_some(), d.time.is_some(), d.offset.is_some()) {
                (true, true, true) => "datetime",
                (true, true, false) => "datetime-local",
                (true, false, _) => "date-local",
                _ => "time-local",
            };
            json!({"type":t,"value":d.to_string()})
        }
        Value::Array(a) => J::Array(a.iter().map(tag).collect()),
        Value::Table(t) => {
            let mut m = Map::new();
            for (k, x) in t { m.insert(k.clone(), tag(x)); }
            J::Object(m)
        }
    }
}

fn main() {
    let stdin = io::stdin();
    let mut out = io::BufWriter::new(io::stdout());
    std::panic::set_hook(Box::new(|_| {}));
    for line in stdin.lock().lines() {
        let path = line.unwrap();
        let bytes = std::fs::read(&path).unwrap();
        let r = std::panic::catch_unwind(|| {
            let s = std::str::from_utf8(&bytes).map_err(|e| e.to_string())?;
            s.parse::<toml::Table>().map_err(|e| e.to_string())
        });
        let rec = match r {
            Err(_) => json!({"f":path,"ok":false,"panic":true,"e":"PANIC"}),
            Ok(Err(e)) => json!({"f":path,"ok":false,"e":e.lines().next().unwrap_or("")}),
            Ok(Ok(t)) => json!({"f":path,"ok":true,"v":tag(&Value::Table(t))}),
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
