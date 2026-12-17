# Expand each case (cases.jl on stdin: {"t", "v"}) with Addressable::Template. Prints {"i", "ok", "s"} or {"i", "ok": false, "e"}.
require "json"; require "addressable/template"
STDIN.each_line.with_index do |l, i|
  c = JSON.parse(l)
  rec = begin
    { i: i, ok: true, s: Addressable::Template.new(c["t"]).expand(c["v"]).to_s.scrub("?") }
  rescue StandardError => e
    { i: i, ok: false, e: "#{e.class}: #{e.message}"[0, 160].scrub("?") }
  end
  STDOUT.write(JSON.generate(rec) + "\n")
end
