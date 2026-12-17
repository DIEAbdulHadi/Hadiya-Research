// Apply each case file ({"doc": ..., "patch": [...]}) with evanphx/json-patch v5; one JSON line per file.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"

	jsonpatch "github.com/evanphx/json-patch/v5"
)

type rec struct {
	F     string          `json:"f"`
	Ok    bool            `json:"ok"`
	V     json.RawMessage `json:"v,omitempty"`
	E     string          `json:"e,omitempty"`
	Panic bool            `json:"panic,omitempty"`
}

func one(path string) (r rec) {
	r.F = path
	defer func() {
		if x := recover(); x != nil {
			r.Ok, r.V, r.E, r.Panic = false, nil, fmt.Sprint("CRASH panic: ", x), true
		}
	}()
	raw, err := os.ReadFile(path)
	if err != nil {
		r.E = err.Error()
		return
	}
	var c struct {
		Doc   json.RawMessage `json:"doc"`
		Patch json.RawMessage `json:"patch"`
	}
	if err := json.Unmarshal(raw, &c); err != nil {
		r.E = "case: " + err.Error()
		return
	}
	p, err := jsonpatch.DecodePatch(c.Patch)
	if err != nil {
		r.E = err.Error()
		return
	}
	opts := jsonpatch.NewApplyOptions()
	opts.EnsurePathExistsOnAdd = false
	out, err := p.ApplyWithOptions(c.Doc, opts)
	if err != nil {
		r.E = err.Error()
		return
	}
	r.Ok, r.V = true, out
	return
}

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	for sc.Scan() {
		if sc.Text() == "" {
			continue
		}
		b, _ := json.Marshal(one(sc.Text()))
		w.Write(append(b, '\n'))
	}
}
