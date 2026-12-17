package yaml_test

import (
	"fmt"
	"math"
	"os"
	"path/filepath"
	"reflect"
	"sync/atomic"
	"testing"

	"github.com/goccy/go-yaml"
)

var rtCount int64

func normRT(v any) any {
	switch x := v.(type) {
	case float64:
		if math.IsNaN(x) {
			return "NaN"
		}
		return x
	case map[string]any:
		m := map[string]any{}
		for k, e := range x {
			m[k] = normRT(e)
		}
		return m
	case []any:
		a := make([]any, len(x))
		for i, e := range x {
			a[i] = normRT(e)
		}
		return a
	}
	return v
}

func keepRT(kind string, b, out []byte, detail string) {
	n := atomic.AddInt64(&rtCount, 1)
	if n > 400 {
		return
	}
	dir := os.Getenv("RT_DIR")
	if dir == "" {
		dir = "/tmp/rt"
	}
	os.MkdirAll(dir, 0o755)
	p := filepath.Join(dir, fmt.Sprintf("%s_%d_%d", kind, os.Getpid(), n))
	os.WriteFile(p+".in.yaml", b, 0o644)
	os.WriteFile(p+".out.yaml", out, 0o644)
	os.WriteFile(p+".txt", []byte(detail), 0o644)
}

// Decode, encode, decode again: the two decoded values must be equal.
func FuzzResearchRoundTrip(f *testing.F) {
	seedDir(f)
	f.Fuzz(func(t *testing.T, b []byte) {
		defer record("roundtrip", b)
		var v any
		if err := yaml.Unmarshal(b, &v); err != nil {
			return
		}
		out, err := yaml.Marshal(v)
		if err != nil {
			keepRT("marshalerr", b, nil, err.Error())
			return
		}
		var w any
		if err := yaml.Unmarshal(out, &w); err != nil {
			keepRT("reparse", b, out, err.Error())
			return
		}
		if !reflect.DeepEqual(normRT(v), normRT(w)) {
			keepRT("diff", b, out, fmt.Sprintf("first:  %#v\nsecond: %#v", v, w))
		}
	})
}
