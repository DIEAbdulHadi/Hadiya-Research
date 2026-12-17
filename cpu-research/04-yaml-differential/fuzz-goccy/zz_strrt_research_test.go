package yaml_test

import (
	"os"
	"path/filepath"
	"fmt"
	"sync/atomic"
	"testing"
	"unicode/utf8"

	"github.com/goccy/go-yaml"
)

var srtCount int64

// A string value written by Marshal must read back as the same string.
func FuzzResearchStringRoundTrip(f *testing.F) {
	for _, s := range []string{"", "a", "&b", "*b", "-", "? x", "'", "\"", "#", "a: b", "0x1", "yes", "null", "~", "a\nb", " a", "a ", "\t", "1e3", "=", "<<", "!x", "%x", "@x", "`x", "|", ">", "[", "{", "a #b", "a:", "-0", ".inf", "0o7"} {
		f.Add(s)
	}
	f.Fuzz(func(t *testing.T, s string) {
		if !utf8.ValidString(s) {
			return
		}
		defer record("strrt", []byte(s))
		for _, shape := range []string{"value", "key", "seq"} {
			var in any
			switch shape {
			case "value":
				in = map[string]any{"k": s}
			case "key":
				in = map[string]any{s: "v"}
			case "seq":
				in = []any{s}
			}
			out, err := yaml.Marshal(in)
			if err != nil {
				continue
			}
			var back any
			err = yaml.Unmarshal(out, &back)
			ok := false
			if err == nil {
				switch shape {
				case "value":
					m, _ := back.(map[string]any)
					v, isStr := m["k"].(string)
					ok = isStr && v == s
				case "key":
					m, _ := back.(map[string]any)
					v, has := m[s]
					ok = has && v == "v" && len(m) == 1
				case "seq":
					a, _ := back.([]any)
					ok = len(a) == 1 && a[0] == s
				}
			}
			if !ok {
				n := atomic.AddInt64(&srtCount, 1)
				if n > 3000 {
					return
				}
				dir := os.Getenv("SRT_DIR")
				os.MkdirAll(dir, 0o755)
				line := fmt.Sprintf("%s\t%q\t%q\t%v\t%#v\n", shape, s, string(out), err, back)
				fh, _ := os.OpenFile(filepath.Join(dir, fmt.Sprintf("w%d.tsv", os.Getpid())), os.O_APPEND|os.O_CREATE|os.O_WRONLY, 0o644)
				fh.WriteString(line)
				fh.Close()
			}
		}
	})
}
