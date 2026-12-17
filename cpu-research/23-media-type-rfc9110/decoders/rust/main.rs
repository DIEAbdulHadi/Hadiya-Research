// Parse each media type (cases.jl on stdin, {"s"}) with the Rust crate named in argv[1]: "mime" (mime 0.3, used
// by hyper's ecosystem and reqwest) or "mediatype" (mediatype 0.20). Prints {"i","ok":true,"t","st","p"} or
// {"i","ok":false,"e"}.
use std::io::{BufRead, Write};
use std::str::FromStr;
use mediatype::ReadParams;
fn main() {
    let which = std::env::args().nth(1).expect("parser name");
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for (i, line) in stdin.lock().lines().enumerate() {
        let v: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let s = v["s"].as_str().unwrap();
        let rec = match which.as_str() {
            "mime" => match s.parse::<mime::Mime>() {
                Ok(m) => serde_json::json!({"i": i, "ok": true, "t": m.type_().as_str(), "st": m.subtype().as_str().to_string() + &m.suffix().map(|x| format!("+{}", x.as_str())).unwrap_or_default(),
                    "p": m.params().map(|(k, v)| vec![k.as_str().to_string(), v.as_str().to_string()]).collect::<Vec<_>>()}),
                Err(e) => serde_json::json!({"i": i, "ok": false, "e": e.to_string()}),
            },
            "mediatype" => match mediatype::MediaTypeBuf::from_str(s) {
                Ok(m) => serde_json::json!({"i": i, "ok": true, "t": m.ty().as_str(), "st": m.subty().as_str().to_string() + &m.suffix().map(|x| format!("+{}", x.as_str())).unwrap_or_default(),
                    "p": m.params().map(|(k, v)| vec![k.as_str().to_string(), v.unquoted_str().to_string()]).collect::<Vec<_>>()}),
                Err(e) => serde_json::json!({"i": i, "ok": false, "e": e.to_string()}),
            },
            _ => panic!("unknown parser"),
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
