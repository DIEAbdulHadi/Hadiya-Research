// Usage: svdec xmod|masterminds < in.jsonl > out.jsonl
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"strings"

	ms "github.com/Masterminds/semver/v3"
	"golang.org/x/mod/semver"
)

type in struct {
	ID any    `json:"id"`
	Op string `json:"op"`
	V  string `json:"v"`
	A  string `json:"a"`
	B  string `json:"b"`
}

func splitIDs(s string) []string {
	if s == "" {
		return []string{}
	}
	return strings.Split(s, ".")
}

func main() {
	which := os.Args[1]
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<24)
	w := bufio.NewWriter(os.Stdout)
	defer w.Flush()
	enc := json.NewEncoder(w)
	enc.SetEscapeHTML(false)
	for sc.Scan() {
		var o in
		if json.Unmarshal(sc.Bytes(), &o) != nil {
			continue
		}
		r := map[string]any{"id": o.ID}
		func() {
			defer func() {
				if p := recover(); p != nil {
					r["err"] = fmt.Sprint("panic: ", p)
				}
			}()
			switch which {
			case "xmod":
				// x/mod/semver wants a leading "v".
				if o.Op == "parse" {
					v := "v" + o.V
					r["ok"] = semver.IsValid(v)
					if semver.IsValid(v) {
						c := strings.TrimPrefix(semver.Canonical(v), "v")
						core := strings.SplitN(strings.SplitN(c, "-", 2)[0], "+", 2)[0]
						parts := strings.Split(core, ".")
						r["norm"] = []any{parts[0], parts[1], parts[2], splitIDs(strings.TrimPrefix(semver.Prerelease(v), "-")), splitIDs(strings.TrimPrefix(semver.Build(v), "+"))}
					}
				} else {
					a, b := "v"+o.A, "v"+o.B
					if semver.IsValid(a) && semver.IsValid(b) {
						r["c"] = semver.Compare(a, b)
					} else {
						r["c"] = nil
					}
				}
			case "masterminds":
				if o.Op == "parse" {
					v, err := ms.StrictNewVersion(o.V)
					r["ok"] = err == nil
					if err == nil {
						r["norm"] = []any{fmt.Sprint(v.Major()), fmt.Sprint(v.Minor()), fmt.Sprint(v.Patch()), splitIDs(v.Prerelease()), splitIDs(v.Metadata())}
					}
				} else {
					a, e1 := ms.StrictNewVersion(o.A)
					b, e2 := ms.StrictNewVersion(o.B)
					if e1 == nil && e2 == nil {
						r["c"] = a.Compare(b)
					} else {
						r["c"] = nil
					}
				}
			}
		}()
		enc.Encode(r)
	}
}
