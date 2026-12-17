# Parse each CSV file (path per line on stdin) with Ruby's CSV (default options).
require "csv"; require "json"
STDIN.read.split("\n").each do |f|
  next if f.empty?
  rec = begin
    t = File.read(f, encoding: "UTF-8")
    { f: f, ok: true, v: CSV.parse(t).map { |r| r.map { |x| x.nil? ? "" : x } } }
  rescue StandardError => e
    { f: f, ok: false, e: "#{e.class}: #{e.message}"[0, 200] }
  end
  STDOUT.write(JSON.generate(rec) + "\n")
end
