// Usage: sfdec < cases.jsonl > out.jsonl   (github.com/dunglas/httpsfv)
// UnmarshalItem/List/Dictionary take the field lines as a slice and combine them themselves.
package main

import (
	"bufio"
	"encoding/base32"
	"encoding/json"
	"fmt"
	"os"
	"strconv"
	"time"

	sfv "github.com/dunglas/httpsfv"
)

type tcase struct {
	ID   int      `json:"id"`
	Type string   `json:"type"`
	Raw  []string `json:"raw"`
}

func bare(v interface{}) interface{} {
	switch x := v.(type) {
	case sfv.Token:
		return map[string]interface{}{"__type": "token", "value": string(x)}
	case sfv.DisplayString:
		return map[string]interface{}{"__type": "displaystring", "value": string(x)}
	case []byte:
		return map[string]interface{}{"__type": "binary", "value": base32.StdEncoding.EncodeToString(x)}
	case time.Time:
		return map[string]interface{}{"__type": "date", "value": x.Unix()}
	case float64:
		return map[string]interface{}{"__decimal": strconv.FormatFloat(x, 'f', -1, 64)}
	default:
		return x
	}
}
func params(p *sfv.Params) []interface{} {
	out := []interface{}{}
	for _, k := range p.Names() {
		v, _ := p.Get(k)
		out = append(out, []interface{}{k, bare(v)})
	}
	return out
}
func member(m sfv.Member) interface{} {
	switch x := m.(type) {
	case sfv.InnerList:
		items := []interface{}{}
		for _, it := range x.Items {
			items = append(items, []interface{}{bare(it.Value), params(it.Params)})
		}
		return []interface{}{items, params(x.Params)}
	case sfv.Item:
		return []interface{}{bare(x.Value), params(x.Params)}
	}
	return nil
}

func main() {
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<26)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for in.Scan() {
		var c tcase
		if json.Unmarshal(in.Bytes(), &c) != nil {
			continue
		}
		r := map[string]interface{}{"id": c.ID}
		func() {
			defer func() {
				if p := recover(); p != nil {
					r["fail"] = fmt.Sprint("panic: ", p)
					r["panic"] = true
				}
			}()
			var sv sfv.StructuredFieldValue
			var err error
			switch c.Type {
			case "item":
				var it sfv.Item
				it, err = sfv.UnmarshalItem(c.Raw)
				if err == nil {
					r["value"] = member(it)
					sv = it
				}
			case "list":
				var l sfv.List
				l, err = sfv.UnmarshalList(c.Raw)
				if err == nil {
					v := []interface{}{}
					for _, m := range l {
						v = append(v, member(m))
					}
					r["value"] = v
					sv = l
				}
			default:
				var d *sfv.Dictionary
				d, err = sfv.UnmarshalDictionary(c.Raw)
				if err == nil {
					v := []interface{}{}
					for _, k := range d.Names() {
						m, _ := d.Get(k)
						v = append(v, []interface{}{k, member(m)})
					}
					r["value"] = v
					sv = d
				}
			}
			if err != nil {
				r["fail"] = err.Error()
				return
			}
			if s, e := sfv.Marshal(sv); e == nil {
				r["ser"] = s
			} else {
				r["ser_error"] = e.Error()
			}
		}()
		b, _ := json.Marshal(r)
		out.Write(b)
		out.WriteByte('\n')
	}
}
