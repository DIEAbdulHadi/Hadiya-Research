#!/bin/sh
# Check 5 .gitignore libraries (7 versions) against git itself.
# Usage: ./run.sh            (20,000 one-pattern cases + 10,000 multi-pattern cases)
#        N1=2000 N2=1000 ./run.sh
#        GIT=/path/to/git ./run.sh   (use an existing git; it should be 2.52 or newer, see README)
# Needs: git, make and a C compiler (to build git 2.56.1), node + npm, python3 + pip, go, cargo.
set -e
N1=${N1:-20000}; N2=${N2:-10000}
GOGIT_COMMIT=f86815aef74a6a5619aa5845210a3512834e5aff; PATHSPEC_COMMIT=74b1b133598d30c10203db11d7ac50b780e769c0
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p "$W"
if [ -z "$GIT" ]; then
  if [ ! -x "$W/gitbin/bin/git" ]; then
    [ -d "$W/git-src" ] || git clone -q --depth 1 --branch v2.56.1 https://github.com/git/git.git "$W/git-src"
    (cd "$W/git-src" && make -s -j4 prefix="$W/gitbin" NO_CURL=1 NO_OPENSSL=1 NO_EXPAT=1 NO_TCLTK=1 NO_GETTEXT=1 NO_PERL=1 NO_PYTHON=1 NO_GITWEB=1 NO_RUST=1 install >/dev/null)
  fi
  GIT=$W/gitbin/bin/git
fi
export GIT; "$GIT" --version
mkdir -p "$W/py" "$W/js" "$W/go" "$W/go-git-main" "$W/rust/src"
cp "$HERE/decoders/py/dec.py" "$W/py/"; [ -d "$W/py/lib" ] || pip3 install -q --target "$W/py/lib" pathspec==1.1.1
[ -d "$W/pathspec" ] || { git clone -q https://github.com/cpburnz/python-pathspec.git "$W/pathspec" && git -C "$W/pathspec" checkout -q $PATHSPEC_COMMIT; }
cp "$HERE/decoders/js/"* "$W/js/"; [ -d "$W/js/node_modules" ] || (cd "$W/js" && npm install -s --no-audit --no-fund)
cp "$HERE/decoders/go/"* "$W/go/"; (cd "$W/go" && go build -o gidec .)
[ -d "$W/go-git" ] || { git clone -q https://github.com/go-git/go-git.git "$W/go-git" && git -C "$W/go-git" checkout -q $GOGIT_COMMIT; }
cp "$HERE/decoders/go-git-main/"* "$W/go-git-main/"; (cd "$W/go-git-main" && GOTOOLCHAIN=auto GOFLAGS=-mod=mod go build -o gidec .)
cp "$HERE/decoders/rust/Cargo.toml" "$HERE/decoders/rust/Cargo.lock" "$W/rust/"; cp "$HERE/decoders/rust/src/main.rs" "$W/rust/src/"; (cd "$W/rust" && cargo build --release -q)
cd "$W"
for set in one multi; do
  if [ $set = one ]; then python3 -I "$HERE/tools/gen.py" "$N1" 7 1 > $set.jsonl; else python3 -I "$HERE/tools/gen.py" "$N2" 11 7 > $set.jsonl; fi
  python3 -I "$HERE/tools/gitref.py" $set.jsonl "$W/tree_$set" > ${set}_git.jsonl
  python3 -I py/dec.py < $set.jsonl > ${set}_pathspec-1.1.1.jsonl
  PATHSPEC_SRC="$W/pathspec" python3 -I py/dec.py < $set.jsonl > ${set}_pathspec-main.jsonl
  (cd js && node dec.mjs < ../$set.jsonl > ../${set}_ignore-js.jsonl)
  go/gidec gogit < $set.jsonl > ${set}_go-git-v5.jsonl
  go-git-main/gidec gogit < $set.jsonl > ${set}_go-git-main.jsonl
  go/gidec sabhiram < $set.jsonl > ${set}_sabhiram.jsonl
  rust/target/release/gidec < $set.jsonl > ${set}_ignore-rs.jsonl 2>/dev/null
  echo "== $set pattern(s) per case"
  python3 -I "$HERE/tools/score.py" $set.jsonl ${set}_git.jsonl pathspec-1.1.1=${set}_pathspec-1.1.1.jsonl pathspec-main=${set}_pathspec-main.jsonl \
    ignore-js=${set}_ignore-js.jsonl go-git-v5=${set}_go-git-v5.jsonl go-git-main=${set}_go-git-main.jsonl sabhiram=${set}_sabhiram.jsonl ignore-rs=${set}_ignore-rs.jsonl
done
