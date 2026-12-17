# Parse each string (cases.jl on stdin) with Ruby's IPAddr.new. Prints {"i", "ok", "b", "s"} or {"i", "ok": false, "e"}.
require "json"; require "ipaddr"
STDIN.each_line.with_index do |l, i|
  s = JSON.parse(l)["s"]
  rec = begin
    a = IPAddr.new(s)
    { i: i, ok: true, b: a.hton.unpack1("H*"), s: a.to_s }
  rescue StandardError => e
    { i: i, ok: false, e: "#{e.class}: #{e.message}"[0, 160].scrub("?") }
  end
  STDOUT.write(JSON.generate(rec) + "\n")
end
