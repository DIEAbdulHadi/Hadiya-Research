// Batch TOML decoder for differential testing (Go: BurntSushi/toml and
// pelletier/go-toml/v2). Usage: tomldec burntsushi|gotoml < paths
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"math"
	"os"
	"strconv"
	"strings"
	"time"
	"unicode/utf8"

	bs "github.com/BurntSushi/toml"
	gt "github.com/pelletier/go-toml/v2"
)

func t(typ, val string) map[string]any { return map[string]any{"type": typ, "value": val} }

func tag(v any) any {
	switch x := v.(type) {
	case map[string]any:
		m := map[string]any{}
		for k, e := range x {
			m[k] = tag(e)
		}
		return m
	case []map[string]any:
		a := []any{}
		for _, e := range x {
			a = append(a, tag(e))
		}
		return a
	case []any:
		a := []any{}
		for _, e := range x {
			a = append(a, tag(e))
		}
		return a
	case string:
		return t("string", x)
	case int64:
		return t("integer", strconv.FormatInt(x, 10))
	case float64:
		if math.IsNaN(x) {
			return t("float", "nan")
		}
		if math.IsInf(x, 0) {
			if x > 0 {
				return t("float", "inf")
			}
			return t("float", "-inf")
		}
		return t("float", strconv.FormatFloat(x, 'g', -1, 64))
	case bool:
		return t("bool", strconv.FormatBool(x))
	case time.Time:
		switch x.Location().String() {
		case "datetime-local":
			return t("datetime-local", x.Format("2006-01-02T15:04:05.999999999"))
		case "date-local":
			return t("date-local", x.Format("2006-01-02"))
		case "time-local":
			return t("time-local", x.Format("15:04:05.999999999"))
		}
		return t("datetime", x.Format(time.RFC3339Nano))
	case gt.LocalDate:
		return t("date-local", x.String())
	case gt.LocalTime:
		return t("time-local", x.String())
	case gt.LocalDateTime:
		return t("datetime-local", x.String())
	}
	return t("UNKNOWN", fmt.Sprintf("%T", v))
}

func main() {
	which := os.Args[1]
	sc := bufio.NewScanner(os.Stdin)
	w := bufio.NewWriter(os.Stdout)
	enc := json.NewEncoder(w)
	for sc.Scan() {
		path := sc.Text()
		b, _ := os.ReadFile(path)
		rec := map[string]any{"f": path}
		func() {
			defer func() {
				if r := recover(); r != nil {
					rec["ok"], rec["panic"], rec["e"] = false, true, fmt.Sprint(r)
				}
			}()
			if !utf8.Valid(b) && which == "never" {
				return
			}
			var m map[string]any
			var err error
			if which == "burntsushi" {
				_, err = bs.Decode(string(b), &m)
			} else {
				err = gt.Unmarshal(b, &m)
			}
			if err != nil {
				rec["ok"], rec["e"] = false, strings.SplitN(err.Error(), "\n", 2)[0]
				return
			}
			rec["ok"], rec["v"] = true, tag(m)
		}()
		enc.Encode(rec)
	}
	w.Flush()
}
