// Parse each CSV file (path per line on stdin) with Go's encoding/csv (FieldsPerRecord = -1, LazyQuotes off).
package main

import (
	"bufio"
	"encoding/csv"
	"encoding/json"
	"fmt"
	"os"
	"strings"
)

func main() {
	sc := bufio.NewScanner(os.Stdin)
	sc.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for sc.Scan() {
		f := sc.Text()
		if f == "" {
			continue
		}
		rec := map[string]any{"f": f}
		func() {
			defer func() {
				if r := recover(); r != nil {
					rec["ok"] = false
					rec["e"] = fmt.Sprint("CRASH panic: ", r)
				}
			}()
			b, err := os.ReadFile(f)
			if err != nil {
				panic(err)
			}
			r := csv.NewReader(strings.NewReader(string(b)))
			r.FieldsPerRecord = -1
			rows, err := r.ReadAll()
			if err != nil {
				rec["ok"] = false
				rec["e"] = err.Error()
				return
			}
			if rows == nil {
				rows = [][]string{}
			}
			rec["ok"] = true
			rec["v"] = rows
		}()
		j, _ := json.Marshal(rec)
		out.Write(j)
		out.WriteString("\n")
	}
}
