// Expand each case (cases.jl on stdin: {"t", "v"}) with github.com/yosida95/uritemplate/v3 or
// github.com/jtacoma/uritemplates. Usage: utdec yosida95|jtacoma. Prints {"i", "ok", "s"} or {"i", "ok": false, "e"}.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"

	"github.com/jtacoma/uritemplates"
	"github.com/yosida95/uritemplate/v3"
)

func text(x any) string {
	switch y := x.(type) {
	case string:
		return y
	case float64:
		return fmt.Sprint(y)
	default:
		return fmt.Sprint(y)
	}
}

func main() {
	which := os.Args[1]
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	enc := json.NewEncoder(out)
	enc.SetEscapeHTML(false)
	for i := 0; in.Scan(); i++ {
		var c struct {
			T string
			V map[string]any
		}
		json.Unmarshal(in.Bytes(), &c)
		rec := map[string]any{"i": i, "ok": false}
		func() {
			defer func() {
				if r := recover(); r != nil {
					rec["e"] = fmt.Sprint("CRASH panic: ", r)
				}
			}()
			if which == "yosida95" {
				t, err := uritemplate.New(c.T)
				if err != nil {
					rec["e"] = err.Error()
					return
				}
				vals := uritemplate.Values{}
				for k, x := range c.V {
					switch y := x.(type) {
					case nil:
					case []any:
						l := []string{}
						for _, z := range y {
							l = append(l, text(z))
						}
						vals.Set(k, uritemplate.List(l...))
					case map[string]any:
						kv := []string{}
						for a, b := range y {
							kv = append(kv, a, text(b))
						}
						vals.Set(k, uritemplate.KV(kv...))
					default:
						vals.Set(k, uritemplate.String(text(y)))
					}
				}
				s, err := t.Expand(vals)
				if err != nil {
					rec["e"] = err.Error()
					return
				}
				rec["ok"], rec["s"] = true, s
			} else {
				t, err := uritemplates.Parse(c.T)
				if err != nil {
					rec["e"] = err.Error()
					return
				}
				vals := map[string]interface{}{}
				for k, x := range c.V {
					switch y := x.(type) {
					case float64:
						vals[k] = text(y)
					default:
						vals[k] = y
					}
				}
				s, err := t.Expand(vals)
				if err != nil {
					rec["e"] = err.Error()
					return
				}
				rec["ok"], rec["s"] = true, s
			}
		}()
		enc.Encode(rec)
	}
}
