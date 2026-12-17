// Decode each case with fxamacker/cbor v2 (Unmarshal into any, default options).
package main

import (
	"bufio"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"

	"github.com/fxamacker/cbor/v2"
)

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for i := 0; sc.Scan(); i++ {
		var c struct{ Hex string }
		json.Unmarshal(sc.Bytes(), &c)
		b, _ := hex.DecodeString(c.Hex)
		rec := map[string]any{"i": i}
		func() {
			defer func() {
				if r := recover(); r != nil {
					rec["ok"], rec["e"] = false, fmt.Sprint("CRASH panic: ", r)
				}
			}()
			var v any
			if err := cbor.Unmarshal(b, &v); err != nil {
				rec["ok"], rec["e"] = false, err.Error()
				return
			}
			s := fmt.Sprintf("%#v", v)
			if len(s) > 120 {
				s = s[:120]
			}
			rec["ok"], rec["v"] = true, s
		}()
		j, _ := json.Marshal(rec)
		out.Write(j)
		out.WriteString("\n")
	}
}
