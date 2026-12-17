# Parse each query string with URI.decode_www_form (Ruby standard library) or Rack::Utils.parse_query.
# Usage: ruby dec.rb uri|rack
require "json"; require "uri"
which = ARGV[0]; require "rack" if which == "rack"
STDIN.each_line.with_index do |l, i|
  q = JSON.parse(l)["q"]
  rec = begin
    if which == "uri" then { i: i, ok: true, pairs: URI.decode_www_form(q) }
    else h = Rack::Utils.parse_query(q); { i: i, ok: true, map: h.transform_values { |v| (v.is_a?(Array) ? v : [v]).map { |x| x.nil? ? "" : x.to_s.scrub("�") } }.transform_keys { |k| k.to_s.scrub("�") } }
    end
  rescue StandardError => e
    { i: i, ok: false, e: "#{e.class}: #{e.message}"[0, 200].scrub("?") }
  end
  rec[:pairs] = rec[:pairs].map { |a| a.map { |x| x.scrub("�") } } if rec[:pairs]
  STDOUT.write(JSON.generate(rec) + "\n")
end
