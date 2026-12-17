// Expand each case (cases.jl on stdin: {"t", "v"}) with iri-string's RFC 6570 templates.
// Prints {"i", "ok", "s"} or {"i", "ok": false, "e"}.
use iri_string::spec::UriSpec;
use iri_string::template::simple_context::{SimpleContext, Value};
use iri_string::template::UriTemplateStr;
use std::io::{BufRead, Write};

fn text(v: &serde_json::Value) -> String {
    match v { serde_json::Value::String(s) => s.clone(), other => other.to_string() }
}

fn main() {
    let out = std::io::stdout();
    let mut out = std::io::BufWriter::new(out.lock());
    for (i, line) in std::io::stdin().lock().lines().enumerate() {
        let c: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let t = c["t"].as_str().unwrap();
        let rec = match UriTemplateStr::new(t) {
            Err(e) => serde_json::json!({"i": i, "ok": false, "e": e.to_string()}),
            Ok(tpl) => {
                let mut ctx = SimpleContext::new();
                for (k, v) in c["v"].as_object().unwrap() {
                    match v {
                        serde_json::Value::Null => {}
                        serde_json::Value::Array(a) => { ctx.insert(k.as_str(), Value::List(a.iter().map(text).collect())); }
                        serde_json::Value::Object(o) => { ctx.insert(k.as_str(), Value::Assoc(o.iter().map(|(a, b)| (a.clone(), text(b))).collect())); }
                        other => { ctx.insert(k.as_str(), Value::String(text(other))); }
                    }
                }
                match tpl.expand::<UriSpec, _>(&ctx) {
                    Ok(s) => serde_json::json!({"i": i, "ok": true, "s": s.to_string()}),
                    Err(e) => serde_json::json!({"i": i, "ok": false, "e": e.to_string()}),
                }
            }
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
