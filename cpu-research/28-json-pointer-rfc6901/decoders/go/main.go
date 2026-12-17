package main
import ("bufio";"encoding/json";"fmt";"os";"github.com/go-openapi/jsonpointer")
func main(){
 sc:=bufio.NewScanner(os.Stdin); sc.Buffer(make([]byte,1024*1024),8*1024*1024)
 w:=bufio.NewWriter(os.Stdout); defer w.Flush()
 for sc.Scan(){
  line:=sc.Bytes(); if len(line)==0 {continue}
  var c struct{ F string `json:"f"`; Doc interface{} `json:"doc"`; Ptr string `json:"ptr"` }
  json.Unmarshal(line,&c)
  rec:=map[string]interface{}{"f":c.F}
  p,err:=jsonpointer.New(c.Ptr)
  if err!=nil { rec["ok"]=false; rec["e"]="parse" } else {
   v,_,err2:=p.Get(c.Doc)
   if err2!=nil { rec["ok"]=false; rec["e"]="get" } else { rec["ok"]=true; rec["v"]=v }
  }
  b,_:=json.Marshal(rec); fmt.Fprintln(w,string(b))
 }
}
