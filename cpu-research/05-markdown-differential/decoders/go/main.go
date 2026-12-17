// Usage: mddec < in.jsonl > out.jsonl   (goldmark v2, CommonMark only, raw HTML kept)
package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"fmt"
	"os"

	"github.com/yuin/goldmark/v2/parser"
	"github.com/yuin/goldmark/v2/renderer/html"
)

func main() {
	p := parser.New()
	r := html.New(html.WithUnsafe())
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<26)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	enc := json.NewEncoder(w)
	enc.SetEscapeHTML(false)
	for sc.Scan() {
		var in struct {
			ID any    `json:"id"`
			MD string `json:"md"`
		}
		if json.Unmarshal(sc.Bytes(), &in) != nil {
			continue
		}
		var buf bytes.Buffer
		out := map[string]any{"id": in.ID}
		func() {
			defer func() {
				if r := recover(); r != nil {
					out["err"] = fmt.Sprint("panic: ", r)
				}
			}()
			src := []byte(in.MD)
			doc := p.Parse(src)
			if err := r.Render(&buf, src, doc); err != nil {
				out["err"] = err.Error()
			} else {
				out["html"] = buf.String()
			}
		}()
		enc.Encode(out)
		w.Flush()
	}
}
