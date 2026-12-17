// Usage: jpdec < in.jsonl > out.jsonl   (github.com/theory/jsonpath, RFC 9535)
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"

	"github.com/theory/jsonpath"
)

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<26)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	enc := json.NewEncoder(w)
	enc.SetEscapeHTML(false)
	for sc.Scan() {
		var o struct {
			ID  any    `json:"id"`
			Q   string `json:"q"`
			Doc any    `json:"doc"`
		}
		d := json.NewDecoder(bytesReader(sc.Bytes()))
		d.UseNumber()
		if d.Decode(&o) != nil {
			continue
		}
		r := map[string]any{"id": o.ID}
		func() {
			defer func() {
				if p := recover(); p != nil {
					r["err"] = fmt.Sprint("panic: ", p)
				}
			}()
			p, err := jsonpath.Parse(o.Q)
			if err != nil {
				r["invalid"] = true
				r["msg"] = err.Error()
				return
			}
			vals := p.Select(o.Doc)
			if vals == nil {
				vals = jsonpath.NodeList{}
			}
			r["values"] = vals
		}()
		enc.Encode(r)
	}
}
