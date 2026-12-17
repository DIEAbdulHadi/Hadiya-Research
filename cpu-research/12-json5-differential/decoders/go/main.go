// Batch JSON5 decoder (github.com/titanous/json5) for differential testing: paths on stdin, one JSON line per file.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"sort"
	"strconv"
	"unicode/utf8"

	"github.com/titanous/json5"
)

type V map[string]interface{}

func num(f float64) string {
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

func conv(v interface{}) V {
	switch x := v.(type) {
	case map[string]interface{}:
		keys := make([]string, 0, len(x))
		for k := range x {
			keys = append(keys, k)
		}
		sort.Strings(keys)
		o := [][]interface{}{}
		for _, k := range keys {
			o = append(o, []interface{}{k, conv(x[k])})
		}
		return V{"o": o}
	case []interface{}:
		a := []V{}
		for _, e := range x {
			a = append(a, conv(e))
		}
		return V{"a": a}
	case string:
		return V{"s": x}
	case float64:
		return V{"n": num(x)}
	case bool:
		return V{"b": x}
	case nil:
		return V{"z": nil}
	}
	return V{"?": fmt.Sprintf("%T %v", v, v)}
}

func one(path string) (rec V) {
	rec = V{"f": path}
	defer func() {
		if r := recover(); r != nil {
			rec["ok"], rec["e"], rec["panic"] = false, fmt.Sprintf("CRASH panic: %v", r), true
		}
	}()
	data, _ := os.ReadFile(path)
	if !utf8.Valid(data) {
		rec["ok"], rec["e"] = false, "not UTF-8"
		return
	}
	var v interface{}
	if err := json5.Unmarshal(data, &v); err != nil {
		e := err.Error()
		if len(e) > 300 {
			e = e[:300]
		}
		rec["ok"], rec["e"] = false, e
		return
	}
	rec["ok"], rec["v"] = true, conv(v)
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
