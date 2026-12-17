#!/bin/sh
# One command: build twelve IP address parsers at the versions I tested (glibc inet_pton and Python ipaddress, Go
# netip and net, Rust std, Ruby IPAddr, Node's net.isIP, is-ip, ipaddr.js parse and isValid, ip-address), generate N
# strings (default 50,000, SEED 1) and score every parser against tools/ref.py, which follows the RFC 3986 grammar
# for IPv4 and IPv6 addresses (RFC 4291 text form) and RFC 5952 for the canonical text. MAIN=1 also clones ipaddr.js
# and Ruby's ipaddr at the commits I tested and scores their main branches.
# Needs Python 3.10+, Node 22+ with npm, Go 1.24+, cargo, Ruby 3 and git.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W/src && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o ipdec .) && (cd rust && cargo build -q --release)
python3 -I tools/gen.py cases.jl ${N:-50000} ${SEED:-1}
sh tools/run.sh cases.jl r1
L="inet_pton ipaddress go-netip go-net rust-std ruby-ipaddr node-net is-ip ipaddr.js ipaddr.js-isValid ip-address"
[ -n "$MAIN" ] && {
  get() { [ -d src/$1 ] || git clone -q $2 src/$1; (cd src/$1 && git checkout -q -f $3); }
  get ipaddr.js https://github.com/whitequark/ipaddr.js.git a129a2e242619dd1f4b8c41b2fd2ea216df7341e
  get ipaddr https://github.com/ruby/ipaddr.git 60490ac6eed9db1314b1b14d73064f4927f79388
  (cd js && IPADDR_SRC=$W/src/ipaddr.js/lib/ipaddr.js node dec.mjs ipaddr.js < ../cases.jl > ../r1_ipaddr.js-main.jl)
  ruby -I src/ipaddr/lib rb/dec.rb < cases.jl > r1_ruby-ipaddr-main.jl
  L="$L ipaddr.js-main ruby-ipaddr-main"; }
python3 -I tools/score.py cases.jl r1 $L
echo "Examples: python3 -I $W/tools/show.py $W/cases.jl $W/r1 LIB wrong|refused|bad|text"
