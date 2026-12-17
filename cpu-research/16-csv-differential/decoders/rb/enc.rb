# Write each table with Ruby's CSV.generate (default options).
require "csv"; require "json"
STDIN.read.split("\n").each do |f|
  next if f.empty?
  rec = begin
    rows = JSON.parse(File.read(f, encoding: "UTF-8")); { f: f, ok: true, t: CSV.generate { |c| rows.each { |r| c << r } } }
  rescue StandardError => e
    { f: f, ok: false, e: "#{e.class}: #{e.message}"[0, 200] }
  end
  STDOUT.write(JSON.generate(rec) + "\n")
end
