// Decode each {"s","alphabet"} (cases.jl on stdin) with Go's encoding/base64 in the mode named by argv[1]:
// std, std-strict, raw-std-strict (std alphabet); url, url-strict, raw-url-strict (url alphabet). The "raw" modes
// expect no padding; the "strict" modes (Go 1.x Encoding.Strict) reject non-canonical trailing bits.
// Prints {"i","ok":true,"hex":...} or {"i","ok":false}.
package main

import (
	"bufio"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"os"
)

func main() {
	mode := os.Args[1]
	var enc *base64.Encoding
	switch mode {
	case "std", "std-strict":
		enc = base64.StdEncoding
	case "raw-std-strict":
		enc = base64.RawStdEncoding
	case "url", "url-strict":
		enc = base64.URLEncoding
	case "raw-url-strict":
		enc = base64.RawURLEncoding
	}
	if mode == "std-strict" || mode == "url-strict" || mode == "raw-std-strict" || mode == "raw-url-strict" {
		enc = enc.Strict()
	}
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	i := 0
	for in.Scan() {
		var c struct {
			S string `json:"s"`
		}
		json.Unmarshal(in.Bytes(), &c)
		rec := map[string]any{"i": i}
		b, err := enc.DecodeString(c.S)
		if err == nil {
			rec["ok"], rec["hex"] = true, hex.EncodeToString(b)
		} else {
			rec["ok"] = false
		}
		bb, _ := json.Marshal(rec)
		out.Write(bb)
		out.WriteByte('\n')
		i++
	}
}
