// Next 3 run times for each case (cases.jl on stdin) with the croner crate (5-field expressions, UTC).
use std::io::{self, BufRead, Write};
use chrono::{DateTime, Utc};
fn one(e: &str, s: &str) -> Result<Vec<String>, String> {
    let cron = e.parse::<croner::Cron>().map_err(|x| x.to_string())?;
    let mut t: DateTime<Utc> = DateTime::parse_from_rfc3339(s).map_err(|x| x.to_string())?.with_timezone(&Utc);
    let mut v = vec![];
    for _ in 0..3 { t = cron.find_next_occurrence(&t, false).map_err(|x| x.to_string())?; v.push(t.format("%Y-%m-%dT%H:%M:%SZ").to_string()); }
    Ok(v)
}
fn main() {
    let mut out = io::BufWriter::new(io::stdout());
    for (i, line) in io::stdin().lock().lines().enumerate() {
        let c: serde_json::Value = serde_json::from_str(&line.unwrap()).unwrap();
        let (e, s) = (c["e"].as_str().unwrap().to_string(), c["start"].as_str().unwrap().to_string());
        let r = std::panic::catch_unwind(|| one(&e, &s));
        let v = match r { Ok(Ok(v)) => serde_json::json!({"i": i, "ok": true, "v": v}), Ok(Err(x)) => serde_json::json!({"i": i, "ok": false, "e": x}), Err(_) => serde_json::json!({"i": i, "ok": false, "e": "CRASH panic"}) };
        writeln!(out, "{}", v).unwrap();
    }
}
