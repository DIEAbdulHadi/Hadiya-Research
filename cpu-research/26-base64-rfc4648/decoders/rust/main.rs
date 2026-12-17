// Decode each {"s","alphabet"} (cases.jl on stdin) with the Rust base64 crate (0.22) in the engine named by
// argv[1]: standard, standard-nopad, url, url-nopad (padding indifferent via GeneralPurpose), and -strict variants
// that set decode_allow_trailing_bits(false) to reject non-canonical trailing bits. Prints {"i","ok","hex"}.
use base64::{engine::{GeneralPurpose, GeneralPurposeConfig, DecodePaddingMode}, alphabet, Engine};
use std::io::{BufRead, Write};
fn engine(name: &str) -> GeneralPurpose {
    let (al, strict, nopad) = match name {
        "standard" => (alphabet::STANDARD, false, false),
        "standard-strict" => (alphabet::STANDARD, true, false),
        "url" => (alphabet::URL_SAFE, false, false),
        "url-strict" => (alphabet::URL_SAFE, true, false),
        _ => panic!("unknown engine"),
    };
    let _ = nopad;
    let cfg = GeneralPurposeConfig::new()
        .with_decode_allow_trailing_bits(!strict)
        .with_decode_padding_mode(DecodePaddingMode::RequireCanonical);
    GeneralPurpose::new(&al, cfg)
}
fn main() {
    let name = std::env::args().nth(1).unwrap();
    let eng = engine(&name);
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for (i, line) in stdin.lock().lines().enumerate() {
        let v: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let s = v["s"].as_str().unwrap();
        let rec = match eng.decode(s) {
            Ok(b) => serde_json::json!({"i": i, "ok": true, "hex": hex(&b)}),
            Err(_) => serde_json::json!({"i": i, "ok": false}),
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
fn hex(b: &[u8]) -> String { b.iter().map(|x| format!("{:02x}", x)).collect() }
