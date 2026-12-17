// Parse each media type (cases.jl on stdin, {"s"}) with Go's mime.ParseMediaType. Prints {"i","ok":true,"t","st",
// "p"} (parameters sorted by name, since Go returns a map) or {"i","ok":false,"e"}.
package main

import (
	"bufio"
	"encoding/json"
	"mime"
	"os"
	"sort"
	"strings"
)

func main() {
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	i := 0
	for in.Scan() {
		var c struct{ S string `json:"s"` }
		if err := json.Unmarshal(in.Bytes(), &c); err != nil {
			panic(err)
		}
		rec := map[string]any{"i": i}
		mt, ps, err := mime.ParseMediaType(c.S)
		if err != nil {
			rec["ok"] = false
			rec["e"] = err.Error()
		} else {
			t, st, _ := strings.Cut(mt, "/")
			keys := make([]string, 0, len(ps))
			for k := range ps {
				keys = append(keys, k)
			}
			sort.Strings(keys)
			p := [][2]string{}
			for _, k := range keys {
				p = append(p, [2]string{k, ps[k]})
			}
			rec["ok"], rec["t"], rec["st"], rec["p"] = true, t, st, p
		}
		b, _ := json.Marshal(rec)
		out.Write(b)
		out.WriteByte('\n')
		i++
	}
}
