// Next 3 run times for each case (cases.jl on stdin) with robfig/cron/v3 (ParseStandard) or adhocore/gronx.
// Usage: crondec robfig|gronx
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"time"

	"github.com/adhocore/gronx"
	"github.com/robfig/cron/v3"
)

func main() {
	which := os.Args[1]
	sc := bufio.NewScanner(os.Stdin)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	for i := 0; sc.Scan(); i++ {
		var c struct{ E, Start string }
		json.Unmarshal(sc.Bytes(), &c)
		rec := map[string]any{"i": i}
		func() {
			defer func() {
				if r := recover(); r != nil {
					rec["ok"], rec["e"] = false, fmt.Sprint("CRASH panic: ", r)
				}
			}()
			t, _ := time.Parse(time.RFC3339, c.Start)
			var v []string
			switch which {
			case "robfig":
				s, err := cron.ParseStandard(c.E)
				if err != nil {
					rec["ok"], rec["e"] = false, err.Error()
					return
				}
				for k := 0; k < 3; k++ {
					t = s.Next(t)
					if t.IsZero() {
						rec["ok"], rec["e"] = false, "no next time"
						return
					}
					v = append(v, t.UTC().Format(time.RFC3339))
				}
			case "gronx":
				if !gronx.IsValid(c.E) {
					rec["ok"], rec["e"] = false, "invalid"
					return
				}
				for k := 0; k < 3; k++ {
					n, err := gronx.NextTickAfter(c.E, t, false)
					if err != nil {
						rec["ok"], rec["e"] = false, err.Error()
						return
					}
					t = n
					v = append(v, t.UTC().Format(time.RFC3339))
				}
			}
			rec["ok"], rec["v"] = true, v
		}()
		j, _ := json.Marshal(rec)
		out.Write(j)
		out.WriteString("\n")
	}
}
