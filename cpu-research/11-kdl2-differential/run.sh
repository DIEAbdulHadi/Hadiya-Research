#!/bin/sh
# One command: build the seven KDL 2.0 decoders at the released versions I tested, fetch the official
# test suite, score every decoder on it, generate N documents (default 40000, seed 1) and compare.
# FIXED=1 also clones the four projects at the commits I patched, applies fixes/*.patch, and reruns
# both comparisons with the patched code. Needs cargo, go, node + npm, python3 (3.12+), ruby with racc.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); N=${N:-40000}; SEED=${SEED:-1}
W=$HERE/work; mkdir -p $W && cd $W
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q kdl-py==1.5.2 ckdl==1.0
gem install -q --install-dir $W/rb-gems --no-document kdl -v 2.2.0 >/dev/null
for d in py js go rust; do ln -sfn $HERE/decoders/$d $d; done
mkdir -p rb && ln -sfn $HERE/decoders/rb/dec.rb rb/dec.rb && ln -sfn $W/rb-gems rb/gems
ln -sfn $HERE/tools tools
(cd js && npm install -q --no-audit --no-fund)
(cd rust && cargo build -q --release)
(cd go && GOFLAGS=-mod=mod go build -o kdldec .)
# official suite at the commit I used
[ -d kdl ] || git clone -q https://github.com/kdl-org/kdl.git
(cd kdl && git checkout -q 89c1087d5e7f530de328f18b6a0fad54ca8ea227)
S=$W/kdl/tests/test_cases
ls $S/input/*.kdl $S/expected_kdl/*.kdl > suite.txt
score() { python3 -I tools/score.py $S kdl-rs=$1_kdl-rs.jl kdl-py=$1_kdl-py.jl ckdl=$1_ckdl.jl kdljs=$1_kdljs.jl bgotink=$1_bgotink.jl gokdl2=$1_gokdl2.jl kdl-rb=$1_kdl-rb.jl; }
# kdl-rb 2.2.0 never returns on an unclosed /* comment, so the released gem is only run on the suite
sh tools/rundec.sh suite.txt suite && score suite
rm -rf gen && python3 -I tools/gen.py gen $N $SEED && ls $W/gen/*.kdl > gen.txt
[ -n "$FIXED" ] || { echo "Set FIXED=1 to compare the generated documents (kdl-rb needs at least the comment fix)."; exit 0; }
src() { [ -d src/$1 ] || git clone -q $2 src/$1; (cd src/$1 && git checkout -q -f $3 && git clean -qfd && git apply $HERE/fixes/$4); }
mkdir -p src
src kdl-rb https://github.com/danini-the-panini/kdl-rb.git c84583c34c31edf7df7fc7e055df843f82deab56 kdl-rb-tokenizer-and-grammar-fixes.patch
(cd src/kdl-rb && racc lib/kdl/kdl.yy -o lib/kdl/kdl.tab.rb && racc lib/kdl/v1/kdl.yy -o lib/kdl/v1/kdl.tab.rb) 2>/dev/null
src kdljs https://github.com/kdl-org/kdljs.git eb94e369d7eeb2c96caafd1c1b0359c47b937737 kdljs-unicode-escapes.patch
ln -sfn $W/js/node_modules src/kdljs/node_modules
src gokdl2 https://github.com/njreid/gokdl2.git d1c878387dc0ba6d18d0ee1685f803574af48c8d gokdl2-newlines-and-string-characters.patch
src kdl-rs https://github.com/kdl-org/kdl-rs.git 443af89348ed63c2392f95eb1985211e77983de3 kdl-rs-inf-identifier.patch
mkdir -p go-fixed rust-fixed/src && cp go/main.go go-fixed/ && cp rust/src/main.rs rust-fixed/src/
(cd go-fixed && rm -f go.mod go.sum && go mod init kdldecfixed >/dev/null 2>&1 && go mod edit -require=github.com/njreid/gokdl2@v0.0.0 -replace=github.com/njreid/gokdl2=$W/src/gokdl2 && GOFLAGS=-mod=mod go build -o kdldec .)
sed "s#kdl = { version = \"=6.7.1\", default-features = false, features = \[\] }#kdl = { path = \"$W/src/kdl-rs\", default-features = false }#" rust/Cargo.toml > rust-fixed/Cargo.toml
(cd rust-fixed && cargo build -q --release)
export GOKDL_BIN=go-fixed/kdldec KDLRB_LIB=$W/src/kdl-rb/lib KDLJS_SRC=$W/src/kdljs KDLRS_BIN=rust-fixed/target/release/kdldec
sh tools/rundec.sh suite.txt suite-fixed && score suite-fixed
sh tools/rundec.sh gen.txt gen-fixed && python3 -I tools/diffkdl.py diff-fixed.json gen-fixed
