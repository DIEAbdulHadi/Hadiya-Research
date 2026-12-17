require 'json'
require 'hana'
STDIN.each_line do |line|
  line = line.chomp
  next if line.empty?
  c = JSON.parse(line)
  rec = {"f" => c["f"]}
  begin
    v = Hana::Pointer.new(c["ptr"]).eval(c["doc"])
    if v.nil?
      rec["ok"] = false; rec["e"] = "nil"
    else
      rec["ok"] = true; rec["v"] = v
    end
  rescue => e
    rec["ok"] = false; rec["e"] = e.class.name
  end
  puts JSON.generate(rec)
end
