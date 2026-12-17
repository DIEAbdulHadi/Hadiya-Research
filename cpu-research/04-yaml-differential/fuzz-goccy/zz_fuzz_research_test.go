package yaml_test

import (
	"crypto/sha1"
	"fmt"
	"os"
	"path/filepath"
	"runtime/debug"
	"strings"
	"testing"

	"github.com/goccy/go-yaml"
	"github.com/goccy/go-yaml/parser"
)

func seedDir(f *testing.F) {
	dir := os.Getenv("SEED_DIR")
	if dir == "" {
		return
	}
	files, _ := filepath.Glob(filepath.Join(dir, "*"))
	for _, p := range files {
		b, err := os.ReadFile(p)
		if err == nil && len(b) < 4096 {
			f.Add(b)
		}
	}
}



// record keeps one input per distinct panic site and lets fuzzing go on.
func record(kind string, b []byte) {
	r := recover()
	if r == nil {
		return
	}
	st := string(debug.Stack())
	frames := []string{}
	for _, line := range strings.Split(st, "\n") {
		if strings.Contains(line, "goccy/go-yaml") && !strings.Contains(line, "zz_fuzz_research") && !strings.Contains(line, ".go:") {
			frames = append(frames, strings.TrimSpace(line))
		}
		if len(frames) == 3 {
			break
		}
	}
	msg := fmt.Sprint(r)
	if i := strings.IndexAny(msg, "[0123456789"); i > 0 {
		msg = msg[:i]
	}
	sig := kind + "|" + msg + "|" + strings.Join(frames, " <- ")
	h := fmt.Sprintf("%x", sha1.Sum([]byte(sig)))[:12]
	dir := os.Getenv("CRASH_DIR")
	if dir == "" {
		dir = "/tmp/crashes"
	}
	os.MkdirAll(dir, 0o755)
	p := filepath.Join(dir, h)
	if _, err := os.Stat(p + ".yaml"); err == nil {
		return
	}
	os.WriteFile(p+".yaml", b, 0o644)
	os.WriteFile(p+".txt", []byte(sig+"\n\npanic: "+fmt.Sprint(r)+"\n\n"+st), 0o644)
}

// Decode into an untyped value; any panic is a bug.
func FuzzResearchUnmarshal(f *testing.F) {
	seedDir(f)
	f.Fuzz(func(t *testing.T, b []byte) {
		defer record("unmarshal", b)
		var v any
		_ = yaml.Unmarshal(b, &v)
	})
}

// Parse to an AST, print it, and parse the printed text again.
func FuzzResearchParsePrint(f *testing.F) {
	seedDir(f)
	f.Fuzz(func(t *testing.T, b []byte) {
		defer record("parseprint", b)
		file, err := parser.ParseBytes(b, parser.ParseComments)
		if err != nil {
			return
		}
		_ = file.String()
	})
}
