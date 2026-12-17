// Usage: dtdec chrono|time|jiff < in.jsonl > out.jsonl
use std::io::{BufRead, Write};

fn main() {
    let which = std::env::args().nth(1).expect("parser");
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        let o: serde_json::Value = serde_json::from_str(&line).unwrap();
        let s = o["s"].as_str().unwrap_or("").to_string();
        let id = o["id"].clone();
        let res = std::panic::catch_unwind(|| -> Option<(i128, i64)> {
            match which.as_str() {
                "chrono" => chrono::DateTime::parse_from_rfc3339(&s).ok().map(|d| {
                    let ns = d.timestamp() as i128 * 1_000_000_000 + d.timestamp_subsec_nanos() as i128;
                    (ns, (d.offset().local_minus_utc() / 60) as i64)
                }),
                "time" => time::OffsetDateTime::parse(&s, &time::format_description::well_known::Rfc3339)
                    .ok()
                    .map(|d| (d.unix_timestamp_nanos(), (d.offset().whole_seconds() / 60) as i64)),
                _ => s.parse::<jiff::Timestamp>().ok().map(|t| (t.as_nanosecond(), 0)),
            }
        });
        let r = match res {
            Ok(Some((ns, off))) => serde_json::json!({"id": id, "ok": true, "ns": ns.to_string(), "off": off}),
            Ok(None) => serde_json::json!({"id": id, "ok": false}),
            Err(_) => serde_json::json!({"id": id, "err": "panic"}),
        };
        writeln!(out, "{}", r).unwrap();
    }
}
