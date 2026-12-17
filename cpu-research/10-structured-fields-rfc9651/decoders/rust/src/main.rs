// Usage: sfdec < cases.jsonl > out.jsonl   (the sfv crate, RFC 9651 mode)
use serde_json::{json, Value};
use sfv::{BareItem, Dictionary, FieldType, Item, List, ListEntry, Parameters, Parser, Version};
use std::io::{BufRead, Write};

fn bare(b: &BareItem) -> Value {
    match b {
        BareItem::Decimal(d) => json!({"__decimal": d.to_string()}),
        BareItem::Integer(i) => json!(i64::from(*i)),
        BareItem::String(s) => json!(s.as_str()),
        BareItem::ByteSequence(v) => json!({"__type": "binary", "value": base32::encode(base32::Alphabet::Rfc4648 { padding: true }, v)}),
        BareItem::Boolean(x) => json!(x),
        BareItem::Token(t) => json!({"__type": "token", "value": t.as_str()}),
        BareItem::Date(d) => json!({"__type": "date", "value": i64::from(d.unix_seconds())}),
        BareItem::DisplayString(s) => json!({"__type": "displaystring", "value": s}),
    }
}
fn params(p: &Parameters) -> Value { Value::Array(p.iter().map(|(k, v)| json!([k.as_str(), bare(v)])).collect()) }
fn item(i: &Item) -> Value { json!([bare(&i.bare_item), params(&i.params)]) }
fn entry(e: &ListEntry) -> Value {
    match e {
        ListEntry::Item(i) => item(i),
        ListEntry::InnerList(l) => json!([Value::Array(l.items.iter().map(item).collect()), params(&l.params)]),
    }
}
fn main() {
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        let c: Value = serde_json::from_str(&line).unwrap();
        let raw: Vec<String> = c["raw"].as_array().unwrap().iter().map(|s| s.as_str().unwrap().to_string()).collect();
        let raw = raw.join(", ");
        let ty = c["type"].as_str().unwrap().to_string();
        let res = std::panic::catch_unwind(|| -> Result<(Value, String), String> {
            let p = Parser::new(raw.as_bytes()).with_version(Version::Rfc9651);
            match ty.as_str() {
                "item" => { let v: Item = p.parse().map_err(|e| e.to_string())?; Ok((item(&v), v.serialize())) }
                "list" => { let v: List = p.parse().map_err(|e| e.to_string())?; Ok((Value::Array(v.iter().map(entry).collect()), v.serialize().unwrap_or_default())) }
                _ => { let v: Dictionary = p.parse().map_err(|e| e.to_string())?;
                       Ok((Value::Array(v.iter().map(|(k, e)| json!([k.as_str(), entry(e)])).collect()), v.serialize().unwrap_or_default())) }
            }
        });
        let r = match res {
            Ok(Ok((v, s))) => json!({"id": c["id"], "value": v, "ser": s}),
            Ok(Err(e)) => json!({"id": c["id"], "fail": e}),
            Err(_) => json!({"id": c["id"], "fail": "panic", "panic": true}),
        };
        writeln!(out, "{}", r).unwrap();
    }
}
