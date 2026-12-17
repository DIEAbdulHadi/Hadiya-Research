// YAML decoder for differential testing (Go: gopkg.in/yaml.v3, goccy/go-yaml).
// Usage: yamldec v3|goccy < paths
package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"os"
	"strings"

	goccy "github.com/goccy/go-yaml"
	v3 "gopkg.in/yaml.v3"
)

func normAny(v any) any {
	switch x := v.(type) {
	case goccy.MapSlice:
		m := [][2]any{}
		for _, it := range x {
			m = append(m, [2]any{normAny(it.Key), normAny(it.Value)})
		}
		return map[string]any{"map": m}
	case map[string]any:
		m := [][2]any{}
		for k, e := range x {
			m = append(m, [2]any{k, normAny(e)})
		}
		return map[string]any{"map": m}
	case []any:
		a := []any{}
		for _, e := range x {
			a = append(a, normAny(e))
		}
		return a
	case string:
		return x
	case nil:
		return "!NoneType:None"
	}
	return fmt.Sprintf("!%T:%v", v, v)
}

func normNode(n *v3.Node) any {
	switch n.Kind {
	case v3.DocumentNode:
		if len(n.Content) == 0 {
			return "!NoneType:None"
		}
		return normNode(n.Content[0])
	case v3.AliasNode:
		return normNode(n.Alias)
	case v3.SequenceNode:
		a := []any{}
		for _, c := range n.Content {
			a = append(a, normNode(c))
		}
		return a
	case v3.MappingNode:
		m := [][2]any{}
		for i := 0; i+1 < len(n.Content); i += 2 {
			if n.Content[i].Tag == "!!merge" {
				continue
			}
			m = append(m, [2]any{normNode(n.Content[i]), normNode(n.Content[i+1])})
		}
		return map[string]any{"map": m}
	case v3.ScalarNode:
		var v any
		if err := n.Decode(&v); err != nil {
			return "!err:" + err.Error()
		}
		if s, ok := v.(string); ok {
			return s
		}
		return normAny(v)
	}
	return "!unknown"
}

func main() {
	which := os.Args[1]
	sc := bufio.NewScanner(os.Stdin)
	enc := json.NewEncoder(os.Stdout)
	for sc.Scan() {
		path := sc.Text()
		b, _ := os.ReadFile(path)
		rec := map[string]any{"f": path}
		func() {
			defer func() {
				if r := recover(); r != nil {
					rec["ok"], rec["crash"], rec["e"] = false, true, fmt.Sprint(r)
				}
			}()
			docs := []any{}
			if which == "v3" {
				d := v3.NewDecoder(bytes.NewReader(b))
				for {
					var n v3.Node
					err := d.Decode(&n)
					if errors.Is(err, io.EOF) {
						break
					}
					if err != nil {
						rec["ok"], rec["e"] = false, strings.SplitN(err.Error(), "\n", 2)[0]
						return
					}
					docs = append(docs, normNode(&n))
				}
			} else {
				d := goccy.NewDecoder(bytes.NewReader(b), goccy.UseOrderedMap())
				for {
					var v any
					err := d.Decode(&v)
					if errors.Is(err, io.EOF) {
						break
					}
					if err != nil {
						rec["ok"], rec["e"] = false, strings.SplitN(err.Error(), "\n", 2)[0]
						return
					}
					docs = append(docs, normAny(v))
				}
			}
			rec["ok"], rec["v"] = true, docs
		}()
		enc.Encode(rec)
	}
}
