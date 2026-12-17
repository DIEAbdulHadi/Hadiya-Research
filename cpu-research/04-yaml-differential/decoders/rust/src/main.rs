// YAML decoder for differential testing (Rust: saphyr). Reads file paths on
// stdin, writes one JSON line per file.
use saphyr::{LoadableYamlNode, Scalar, Yaml};
use serde_json::{json, Value as J};
use std::io::{self, BufRead, Write};

fn norm(y: &Yaml) -> J {
    match y {
        Yaml::Value(Scalar::String(s)) => J::String(s.to_string()),
        Yaml::Value(Scalar::Null) => J::String("!NoneType:None".into()),
        Yaml::Value(Scalar::Boolean(b)) => J::String(format!("!bool:{}", b)),
        Yaml::Value(Scalar::Integer(i)) => J::String(format!("!int:{}", i)),
        Yaml::Value(Scalar::FloatingPoint(f)) => J::String(format!("!float:{}", f)),
        Yaml::Representation(s, _, _) => J::String(s.to_string()),
        Yaml::Sequence(a) => J::Array(a.iter().map(norm).collect()),
        Yaml::Mapping(m) => json!({"map": m.iter().map(|(k, v)| json!([norm(k), norm(v)])).collect::<Vec<_>>()}),
        Yaml::Tagged(_, inner) => norm(inner),
        Yaml::Alias(n) => J::String(format!("!alias:{}", n)),
        Yaml::BadValue => J::String("!bad".into()),
    }
}

fn main() {
    let mut out = io::BufWriter::new(io::stdout());
    std::panic::set_hook(Box::new(|_| {}));
    for line in io::stdin().lock().lines() {
        let path = line.unwrap();
        let bytes = std::fs::read(&path).unwrap();
        let r = std::panic::catch_unwind(|| {
            let s = std::str::from_utf8(&bytes).map_err(|e| e.to_string())?;
            Yaml::load_from_str(s).map_err(|e| e.to_string())
        });
        let rec = match r {
            Err(_) => json!({"f": path, "ok": false, "crash": true, "e": "PANIC"}),
            Ok(Err(e)) => json!({"f": path, "ok": false, "e": e}),
            Ok(Ok(docs)) => json!({"f": path, "ok": true, "v": docs.iter().map(norm).collect::<Vec<_>>()}),
        };
        writeln!(out, "{}", rec).unwrap();
    }
}
