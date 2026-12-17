// Parse each tag (cases.jl on stdin, {"s"}) with golang.org/x/text/language. language.Parse canonicalizes and
// reports an error for ill-formed or unregistered subtags; it also reports a ValueError (well-formed but the
// subtag is not registered). Prints {"i","ok":bool,"canon":string} or {"i","ok":false,"wellformed":bool,"e":...}.
package main

import (
	"bufio"
	"encoding/json"
	"os"

	"golang.org/x/text/language"
)

func main() {
	in := bufio.NewScanner(os.Stdin)
	in.Buffer(make([]byte, 1<<20), 1<<20)
	out := bufio.NewWriter(os.Stdout)
	defer out.Flush()
	i := 0
	for in.Scan() {
		var c struct{ S string `json:"s"` }
		json.Unmarshal(in.Bytes(), &c)
		rec := map[string]any{"i": i}
		t, err := language.Parse(c.S)
		if err == nil {
			rec["ok"], rec["canon"] = true, t.String()
		} else {
			rec["ok"] = false
			rec["e"] = err.Error()
			// A ValueError means it was well-formed but a subtag is not registered.
			_, ve := err.(language.ValueError)
			rec["wellformed"] = ve
		}
		b, _ := json.Marshal(rec)
		out.Write(b)
		out.WriteByte('\n')
		i++
	}
}
