// Batch KDL 2.0 decoder (gokdl2, v2 only) for differential testing: paths on stdin, one JSON line per file.
package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"fmt"
	"math"
	"math/big"
	"os"
	"strconv"
	"unicode/utf8"

	kdl "github.com/njreid/gokdl2"
	"github.com/njreid/gokdl2/document"
)

type V map[string]interface{}

func tag(t document.TypeAnnotation, empty bool) interface{} {
	if t == "" && !empty {
		return nil
	}
	return string(t)
}

func fnum(f float64) string {
	switch {
	case math.IsNaN(f):
		return "nan"
	case math.IsInf(f, 1):
		return "inf"
	case math.IsInf(f, -1):
		return "-inf"
	}
	return strconv.FormatFloat(f, 'g', -1, 64)
}

func val(v *document.Value) V {
	t := tag(v.Type, v.EmptyType)
	switch x := v.Value.(type) {
	case nil:
		return V{"t": t, "k": "z", "v": nil}
	case bool:
		return V{"t": t, "k": "b", "v": x}
	case string:
		return V{"t": t, "k": "s", "v": x}
	case float64:
		return V{"t": t, "k": "n", "v": fnum(x)}
	case float32:
		return V{"t": t, "k": "n", "v": fnum(float64(x))}
	case *big.Int:
		return V{"t": t, "k": "n", "v": x.String()}
	case *big.Float:
		return V{"t": t, "k": "n", "v": x.Text('g', -1)}
	case int, int8, int16, int32, int64, uint, uint8, uint16, uint32, uint64:
		return V{"t": t, "k": "n", "v": fmt.Sprint(x)}
	default:
		return V{"t": t, "k": "?", "v": fmt.Sprintf("%T %v", x, x)}
	}
}

func node(n *document.Node) V {
	a := []V{}
	for _, x := range n.Arguments {
		a = append(a, val(x))
	}
	p := [][]interface{}{}
	for k, x := range n.Properties.Unordered() {
		p = append(p, []interface{}{k, val(x)})
	}
	c := []V{}
	for _, x := range n.Children {
		c = append(c, node(x))
	}
	name := ""
	if n.Name != nil {
		if s, ok := n.Name.Value.(string); ok {
			name = s
		} else {
			name = fmt.Sprint(n.Name.Value)
		}
	}
	return V{"t": tag(n.Type, n.EmptyType), "n": name, "a": a, "p": p, "c": c}
}

func one(path string) (rec V) {
	rec = V{"f": path}
	defer func() {
		if r := recover(); r != nil {
			rec["ok"] = false
			rec["e"] = fmt.Sprintf("CRASH panic: %v", r)
			rec["panic"] = true
		}
	}()
	data, _ := os.ReadFile(path)
	if !utf8.Valid(data) {
		rec["ok"] = false
		rec["e"] = "not UTF-8"
		return
	}
	doc, err := kdl.ParseWithOptions(bytes.NewReader(data), kdl.ParseOptions{Version: kdl.ParseVersionV2})
	if err != nil {
		rec["ok"] = false
		e := err.Error()
		if len(e) > 300 {
			e = e[:300]
		}
		rec["e"] = e
		return
	}
	nodes := []V{}
	for _, n := range doc.Nodes {
		nodes = append(nodes, node(n))
	}
	rec["ok"] = true
	rec["v"] = nodes
	return
}

func main() {
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	enc := json.NewEncoder(out)
	enc.SetEscapeHTML(false)
	for in.Scan() {
		if p := in.Text(); p != "" {
			enc.Encode(one(p))
		}
	}
}
