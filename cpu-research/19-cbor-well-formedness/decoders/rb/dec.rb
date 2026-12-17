# Decode each case with the cbor gem (CBOR.decode).
require "json"; require "cbor"
STDIN.each_line.with_index do |l, i|
  c = JSON.parse(l)
  rec = begin
    { i: i, ok: true, v: CBOR.decode([c["hex"]].pack("H*")).inspect[0, 120].scrub("?") }
  rescue SystemStackError => e
    { i: i, ok: false, e: "CRASH SystemStackError" }
  rescue StandardError => e
    { i: i, ok: false, e: "#{e.class}: #{e.message}"[0, 200].scrub("?") }
  end
  STDOUT.write(JSON.generate(rec) + "\n")
end
