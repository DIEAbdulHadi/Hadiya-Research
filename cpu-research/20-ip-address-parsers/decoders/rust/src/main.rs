// Parse each string (cases.jl on stdin) with Rust's std::net::IpAddr::from_str.
// Prints {"i", "ok", "b", "s"} or {"i", "ok": false, "e"}.
use std::io::{BufRead, Write};
use std::net::IpAddr;
fn main() {
    let out = std::io::stdout();
    let mut out = std::io::BufWriter::new(out.lock());
    for (i, line) in std::io::stdin().lock().lines().enumerate() {
        let v: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let s = v["s"].as_str().unwrap();
        let rec = match s.parse::<IpAddr>() {
            Ok(a) => {
                let b: Vec<u8> = match a { IpAddr::V4(x) => x.octets().to_vec(), IpAddr::V6(x) => x.octets().to_vec() };
                let h: String = b.iter().map(|x| format!("{:02x}", x)).collect();
                serde_json::json!({"i": i, "ok": true, "b": h, "s": a.to_string()})
            }
            Err(e) => serde_json::json!({"i": i, "ok": false, "e": e.to_string()}),
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
