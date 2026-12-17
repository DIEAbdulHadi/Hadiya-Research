// Usage: dtdec [strict] < in.jsonl > out.jsonl
// Default: time.Parse with time.RFC3339Nano. strict: Time.UnmarshalText.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"math/big"
	"os"
	"time"
)

func main() {
	sc := bufio.NewScanner(os.Stdin)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	enc := json.NewEncoder(w)
	for sc.Scan() {
		var o struct {
			ID any    `json:"id"`
			S  string `json:"s"`
		}
		json.Unmarshal(sc.Bytes(), &o)
		r := map[string]any{"id": o.ID}
		func() {
			defer func() {
				if p := recover(); p != nil {
					r["err"] = fmt.Sprint("panic: ", p)
				}
			}()
			var t time.Time
			var err error
			if len(os.Args) > 1 && os.Args[1] == "strict" {
				// Time.UnmarshalText is Go's strict RFC 3339 path (used by encoding/json).
				err = t.UnmarshalText([]byte(o.S))
			} else {
				t, err = time.Parse(time.RFC3339Nano, o.S)
			}
			if err != nil {
				r["ok"] = false
				return
			}
			r["ok"] = true
			ns := new(big.Int).Mul(big.NewInt(t.Unix()), big.NewInt(1e9))
			ns.Add(ns, big.NewInt(int64(t.Nanosecond())))
			r["ns"] = ns.String()
			_, off := t.Zone()
			r["off"] = off / 60
		}()
		enc.Encode(r)
	}
}
