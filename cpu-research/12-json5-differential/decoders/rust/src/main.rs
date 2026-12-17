// Batch JSON5 decoder for differential testing: `j5dec json5|serde_json5`, paths on stdin, one JSON line per file.
use serde::de::{self, Deserializer, MapAccess, SeqAccess, Visitor};
use serde::Deserialize;
use serde_json::{json, Value};
use std::fmt;
use std::io::{self, BufRead, Write};

// Our own value type, so that NaN, Infinity and every number survive the trip.
struct J(Value);
fn num(f: f64) -> Value {
    if f.is_nan() { json!({"n": "nan"}) } else if f.is_infinite() { json!({"n": if f > 0.0 { "inf" } else { "-inf" }}) }
    else { json!({"n": format!("{:?}", f)}) }
}
impl<'de> Deserialize<'de> for J {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<J, D::Error> {
        struct Vis;
        impl<'de> Visitor<'de> for Vis {
            type Value = J;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result { f.write_str("any JSON5 value") }
            fn visit_bool<E>(self, v: bool) -> Result<J, E> { Ok(J(json!({"b": v}))) }
            fn visit_i64<E>(self, v: i64) -> Result<J, E> { Ok(J(json!({"n": v.to_string()}))) }
            fn visit_u64<E>(self, v: u64) -> Result<J, E> { Ok(J(json!({"n": v.to_string()}))) }
            fn visit_f64<E>(self, v: f64) -> Result<J, E> { Ok(J(num(v))) }
            fn visit_str<E: de::Error>(self, v: &str) -> Result<J, E> { Ok(J(json!({"s": v}))) }
            fn visit_string<E: de::Error>(self, v: String) -> Result<J, E> { Ok(J(json!({"s": v}))) }
            fn visit_unit<E>(self) -> Result<J, E> { Ok(J(json!({"z": null}))) }
            fn visit_none<E>(self) -> Result<J, E> { Ok(J(json!({"z": null}))) }
            fn visit_some<D: Deserializer<'de>>(self, d: D) -> Result<J, D::Error> { J::deserialize(d) }
            fn visit_seq<A: SeqAccess<'de>>(self, mut s: A) -> Result<J, A::Error> {
                let mut a = vec![];
                while let Some(J(v)) = s.next_element()? { a.push(v); }
                Ok(J(json!({"a": a})))
            }
            fn visit_map<A: MapAccess<'de>>(self, mut m: A) -> Result<J, A::Error> {
                let mut o = vec![];
                while let Some((k, J(v))) = m.next_entry::<String, J>()? { o.push(json!([k, v])); }
                Ok(J(json!({"o": o})))
            }
        }
        d.deserialize_any(Vis)
    }
}
fn main() {
    let which = std::env::args().nth(1).unwrap_or_default();
    let mut out = io::BufWriter::new(io::stdout());
    for line in io::stdin().lock().lines() {
        let path = line.unwrap(); if path.is_empty() { continue; }
        let bytes = std::fs::read(&path).unwrap();
        let rec = match String::from_utf8(bytes) {
            Err(_) => json!({"f": path, "ok": false, "e": "not UTF-8"}),
            Ok(text) => {
                let r = std::panic::catch_unwind(|| -> Result<J, String> {
                    if which == "json5" { json5::from_str::<J>(&text).map_err(|e| e.to_string()) }
                    else { serde_json5::from_str::<J>(&text).map_err(|e| e.to_string()) }
                });
                match r {
                    Ok(Ok(J(v))) => json!({"f": path, "ok": true, "v": v}),
                    Ok(Err(e)) => json!({"f": path, "ok": false, "e": e.chars().take(300).collect::<String>()}),
                    Err(_) => json!({"f": path, "ok": false, "e": "CRASH panic", "panic": true}),
                }
            }
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
