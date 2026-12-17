// Parse each query string with net/url.ParseQuery; prints {"i", "ok", "map" | "e"}.
package main

import (
	"bufio"
	"encoding/json"
	"net/url"
	"os"
	"strings"
)

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for i := 0; sc.Scan(); i++ {
		var c struct{ Q string }
		json.Unmarshal(sc.Bytes(), &c)
		rec := map[string]any{"i": i}
		v, err := url.ParseQuery(c.Q)
		if err != nil {
			rec["ok"], rec["e"] = false, err.Error()
		} else {
			m := map[string][]string{}
			for k, vs := range v {
				m[strings.ToValidUTF8(k, "�")] = vs
				for j := range vs {
					vs[j] = strings.ToValidUTF8(vs[j], "�")
				}
			}
			rec["ok"], rec["map"] = true, m
		}
		j, _ := json.Marshal(rec)
		out.Write(j)
		out.WriteString("\n")
	}
}
