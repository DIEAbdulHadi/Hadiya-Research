#!/bin/sh
# Run every IP address parser on a cases file. Usage: run.sh CASES OUTPREFIX (from the work dir)
C=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
for w in ipaddress inet_pton; do python3 -I py/dec.py $w < $C > ${P}_$w.jl & done
for w in node-net is-ip ipaddr.js ipaddr.js-isValid ip-address; do (cd js && node dec.mjs $w < $C > ${P}_$w.jl) & done
for w in netip net; do go/ipdec $w < $C > ${P}_go-$w.jl & done
rust/target/release/ipdec < $C > ${P}_rust-std.jl &
ruby rb/dec.rb < $C > ${P}_ruby-ipaddr.jl &
wait
