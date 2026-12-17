// Parse each string (cases.jl on stdin) with Go's net/netip.ParseAddr or net.ParseIP.
// Usage: ipdec netip|net. Prints {"i", "ok", "b", "s"} or {"i", "ok": false, "e"}.
package main

import (
	"bufio"
	"encoding/hex"
	"encoding/json"
	"net"
	"net/netip"
	"os"
	"strings"
)

func main() {
	which := os.Args[1]
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	enc := json.NewEncoder(out)
	enc.SetEscapeHTML(false)
	for i := 0; in.Scan(); i++ {
		var c struct{ S string }
		json.Unmarshal(in.Bytes(), &c)
		rec := map[string]any{"i": i, "ok": false}
		if which == "netip" {
			if a, err := netip.ParseAddr(c.S); err != nil {
				rec["e"] = err.Error()
			} else {
				b := a.AsSlice()
				rec["ok"], rec["b"], rec["s"] = true, hex.EncodeToString(b), a.String()
			}
		} else {
			if a := net.ParseIP(c.S); a == nil {
				rec["e"] = "nil"
			} else {
				b := []byte(a)
				if !strings.Contains(c.S, ":") && a.To4() != nil {
					b = a.To4()
				}
				rec["ok"], rec["b"], rec["s"] = true, hex.EncodeToString(b), a.String()
			}
		}
		enc.Encode(rec)
	}
}
