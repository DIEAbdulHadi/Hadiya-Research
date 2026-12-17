// URL decoder for differential testing (Rust url crate, WHATWG getters).
// Reads JSON lines {"i": input, "b": base or null}; writes one result per line.
use serde_json::{json, Value};
use std::io::{self, BufRead, Write};
use url::{quirks, Url};

fn main() {
    let mut out = io::BufWriter::new(io::stdout());
    for line in io::stdin().lock().lines() {
        let v: Value = serde_json::from_str(&line.unwrap()).unwrap();
        let input = v["i"].as_str().unwrap();
        let parsed = match v["b"].as_str() {
            Some(b) => Url::parse(b).and_then(|base| Url::options().base_url(Some(&base)).parse(input)),
            None => Url::parse(input),
        };
        let rec = match parsed {
            Err(_) => json!({"ok": false}),
            Ok(u) => json!({"ok": true, "href": quirks::href(&u), "protocol": quirks::protocol(&u),
                "username": quirks::username(&u), "password": quirks::password(&u), "hostname": quirks::hostname(&u),
                "port": quirks::port(&u), "pathname": quirks::pathname(&u), "search": quirks::search(&u), "hash": quirks::hash(&u)}),
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
