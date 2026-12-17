# Batch KDL 2.0 decoder (kdl-rb) for differential testing: paths on stdin, one JSON line per file.
require "json"
require "kdl"

def num(x)
  return x.to_s if x.is_a?(Integer)
  return "nan" if x.nan?
  return (x > 0 ? "inf" : "-inf") if x.infinite?
  x.is_a?(BigDecimal) ? x.to_s("F") : x.to_s
end

def val(v)
  t = v.type
  x = v.value
  case x
  when String then {t: t, k: "s", v: x}
  when true, false then {t: t, k: "b", v: x}
  when nil then {t: t, k: "z", v: nil}
  when Numeric then {t: t, k: "n", v: num(x)}
  else {t: t, k: "?", v: x.inspect}
  end
end

def node(n)
  {t: n.type, n: n.name, a: n.arguments.map { |a| val(a) },
   p: n.properties.map { |k, v| [k, val(v)] }, c: n.children.map { |c| node(c) }}
end

$stdin.read.split("\n").each do |path|
  next if path.empty?
  rec = {f: path}
  raw = File.binread(path)
  text = raw.dup.force_encoding("UTF-8")
  if !text.valid_encoding?
    rec[:ok] = false; rec[:e] = "not UTF-8"
  else
    begin
      rec[:v] = KDL.parse(text, version: 2).nodes.map { |n| node(n) }; rec[:ok] = true
    rescue KDL::ParseError, Racc::ParseError => e
      rec[:ok] = false; rec[:e] = e.message[0, 300]
    rescue SystemStackError, StandardError => e
      rec[:ok] = false; rec[:e] = "CRASH #{e.class}: #{e.message[0, 200]}"; rec[:panic] = true
    end
  end
  puts JSON.generate(rec)
end
