// Usage: mddec pulldown-cmark|comrak < in.jsonl > out.jsonl
use std::io::{BufRead, Write};

fn main() {
    let which = std::env::args().nth(1).expect("renderer");
    let stdin = std::io::stdin();
    let mut out = std::io::BufWriter::new(std::io::stdout());
    for line in stdin.lock().lines() {
        let line = line.unwrap();
        if line.trim().is_empty() { continue; }
        let v: serde_json::Value = serde_json::from_str(&line).unwrap();
        let md = v["md"].as_str().unwrap_or("").to_string();
        let res = std::panic::catch_unwind(|| -> String {
            if which == "pulldown-cmark" {
                let parser = pulldown_cmark::Parser::new_ext(&md, pulldown_cmark::Options::empty());
                let mut s = String::new();
                pulldown_cmark::html::push_html(&mut s, parser);
                s
            } else {
                let mut opts = comrak::Options::default();
                opts.render.r#unsafe = true;
                comrak::markdown_to_html(&md, &opts)
            }
        });
        let o = match res {
            Ok(h) => serde_json::json!({"id": v["id"], "html": h}),
            Err(_) => serde_json::json!({"id": v["id"], "err": "panic"}),
        };
        writeln!(out, "{}", o).unwrap();
        out.flush().unwrap();
    }
}
