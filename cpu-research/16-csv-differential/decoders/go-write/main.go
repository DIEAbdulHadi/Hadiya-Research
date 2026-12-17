// Write each table with Go's encoding/csv Writer (defaults: LF, UseCRLF false).
package main

import (
	"bufio"
	"bytes"
	"encoding/csv"
	"encoding/json"
	"os"
)

func main() {
	sc := bufio.NewScanner(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for sc.Scan() {
		f := sc.Text()
		if f == "" {
			continue
		}
		rec := map[string]any{"f": f}
		var rows [][]string
		b, _ := os.ReadFile(f)
		if err := json.Unmarshal(b, &rows); err != nil {
			rec["ok"], rec["e"] = false, err.Error()
		} else {
			var buf bytes.Buffer
			w := csv.NewWriter(&buf)
			if err := w.WriteAll(rows); err != nil {
				rec["ok"], rec["e"] = false, err.Error()
			} else {
				rec["ok"], rec["t"] = true, buf.String()
			}
		}
		j, _ := json.Marshal(rec)
		out.Write(j)
		out.WriteString("\n")
	}
}
