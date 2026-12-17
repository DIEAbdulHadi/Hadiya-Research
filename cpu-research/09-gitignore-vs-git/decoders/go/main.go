// Usage: gidec gogit|sabhiram < cases.jsonl > out.jsonl
// gogit:    github.com/go-git/go-git/v5/plumbing/format/gitignore (the matcher go-git uses)
// sabhiram: github.com/sabhiram/go-gitignore
// Same rule as the other harnesses: parents first, then the path itself.
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"strings"

	gitignore "github.com/go-git/go-git/v5/plumbing/format/gitignore"
	sab "github.com/sabhiram/go-gitignore"
)

type entry struct {
	P   string `json:"p"`
	Dir bool   `json:"dir"`
}
type tcase struct {
	ID    int      `json:"id"`
	Lines []string `json:"lines"`
	Paths []entry  `json:"paths"`
}

func main() {
	which := os.Args[1]
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<24)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for in.Scan() {
		var c tcase
		if err := json.Unmarshal(in.Bytes(), &c); err != nil {
			continue
		}
		r := map[string]any{"id": c.ID}
		func() {
			defer func() {
				if p := recover(); p != nil {
					r["error"] = fmt.Sprint("panic: ", p)
				}
			}()
			var ign func(p string, dir bool) bool
			if which == "gogit" {
				var ps []gitignore.Pattern
				for _, l := range c.Lines {
					// go-git's own reader skips comments and blank lines before ParsePattern.
					if strings.HasPrefix(l, "#") || len(strings.TrimSpace(l)) == 0 {
						continue
					}
					ps = append(ps, gitignore.ParsePattern(l, nil))
				}
				m := gitignore.NewMatcher(ps)
				ign = func(p string, dir bool) bool { return m.Match(strings.Split(p, "/"), dir) }
			} else {
				g := sab.CompileIgnoreLines(c.Lines...)
				ign = func(p string, dir bool) bool {
					if dir {
						p += "/"
					}
					return g.MatchesPath(p)
				}
			}
			res := make([]bool, len(c.Paths))
			for i, e := range c.Paths {
				parts := strings.Split(e.P, "/")
				v := false
				for k := 1; k < len(parts) && !v; k++ {
					v = ign(strings.Join(parts[:k], "/"), true)
				}
				res[i] = v || ign(e.P, e.Dir)
			}
			r["ignored"] = res
		}()
		b, _ := json.Marshal(r)
		out.Write(b)
		out.WriteByte('\n')
	}
}
