// Parse each {"s"} as an Expires attribute via Go net/http: build "Set-Cookie: x=y; Expires=<s>" and read the
// cookie's Expires. Prints {"i","ts":epoch|null}.
package main
import ("bufio";"encoding/json";"net/http";"os")
func main(){
 in:=bufio.NewScanner(os.Stdin); in.Buffer(make([]byte,1<<20),1<<20)
 out:=bufio.NewWriter(os.Stdout); defer out.Flush(); i:=0
 for in.Scan(){
  var c struct{ S string `json:"s"` }; json.Unmarshal(in.Bytes(),&c)
  h:=http.Header{}; h.Add("Set-Cookie","x=y; Expires="+c.S)
  rsp:=http.Response{Header:h}; cks:=rsp.Cookies()
  var ts any=nil
  if len(cks)>0 && !cks[0].Expires.IsZero(){ ts=cks[0].Expires.Unix() }
  b,_:=json.Marshal(map[string]any{"i":i,"ts":ts}); out.Write(b); out.WriteByte('\n'); i++
 }
}
