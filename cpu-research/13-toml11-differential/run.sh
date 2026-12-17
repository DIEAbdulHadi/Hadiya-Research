#!/bin/sh
# One command: install ten TOML 1.1 parsers at the versions I tested, score them on toml-test's TOML 1.1 cases,
# generate N documents (default 100000, seed 1) and compare. FIXED=1 also clones smol-toml, js-toml and
# toml-eslint-parser at the commits I patched, applies fixes/*.patch, runs their own tests (through the vitest
# stand-in in decoders/js/tsrun), and reruns the comparisons with the patched code and with tomlkit's main branch.
# Needs cargo, go, node 22.7+ with npm, python3, make and a C compiler.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); N=${N:-100000}; SEED=${SEED:-1}
W=$HERE/work; mkdir -p $W/src && cd $W
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q tomli==2.5.0 tomlkit==0.15.3 rtoml==0.14.0
for d in py js go rust; do ln -sfn $HERE/decoders/$d $d; done
ln -sfn $HERE/tools tools
(cd js && npm install -q --no-audit --no-fund)
(cd rust && cargo build -q --release)
(cd go && GOFLAGS=-mod=mod go build -o tomldec .)
src() { [ -d src/$1 ] || git clone -q $2 src/$1; (cd src/$1 && git checkout -q -f $3 && git clean -qfd -e node_modules); }
src toml-test https://github.com/toml-lang/toml-test.git 96fd088448ec0f4d9f061c730ed7854399c46faf
src tomlc17 https://github.com/cktan/tomlc17.git 93f6a3eedeaeba594cd6b8831222e1e036823142
(cd src/tomlc17 && make -s >/dev/null && cd test/stdtest && make -s >/dev/null)
TT=$W/src/toml-test/tests
grep '\.toml$' $TT/files-toml-1.1.0 | sed "s|^|$TT/|" > suite.txt
LIBS="tomli tomlkit rtoml js-toml toml-eslint-parser smol-toml burntsushi go-toml rust-toml tomlc17"
sh tools/rundec.sh suite.txt suite && python3 -I tools/score.py $TT suite $LIBS
rm -rf gen && python3 -I tools/gen.py gen $N $SEED && find $W/gen -name '*.toml' | sort > gen.txt
sh tools/rundec.sh gen.txt gen && python3 -I tools/difftoml.py diff.json gen
rm -rf frac && python3 -I tools/fracgen.py frac 3000 1 && find $W/frac -name '*.toml' | sort > frac.txt
sh tools/rundec.sh frac.txt frac && python3 -I tools/difftoml.py diff-frac.json frac | head -1
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun with my patches."; exit 0; }
src smol-toml https://github.com/squirrelchat/smol-toml.git bba6a4bbd29ece3230c1755090b197049e2075ea
src js-toml https://github.com/sunnyadn/js-toml.git 7e5e863c0be4bb01bbb73dbfb19da15b39c9592f
src toml-eslint-parser https://github.com/ota-meshi/toml-eslint-parser.git 12bf5dade58cd48c50b2ae216ff99792ec50aa12
src tomlkit https://github.com/python-poetry/tomlkit.git cb9cb4c4a434463891592479e1c01cabe5d68e06
# the TypeScript sources import their runtime dependencies, which the npm install above already brought in
for p in js-toml toml-eslint-parser; do ln -sfn $W/js/node_modules src/$p/node_modules; done
export JSFLAGS="--experimental-transform-types --no-warnings --import $W/js/tsrun/register.mjs"
T="node $JSFLAGS $W/js/tsrun/run-tests.mjs"
echo "smol-toml's own tests before the fix:"; (cd src/smol-toml && $T test/*.test.ts | tail -1)
echo "js-toml's own tests before the fix (tomlTest.ts needs glob and is left out):"; (cd src/js-toml && $T test.setup.ts $(ls test/*.ts | grep -v tomlTest) | grep passed)
for p in smol-toml js-toml toml-eslint-parser; do (cd src/$p && git apply $HERE/fixes/$p-*.patch); done
echo "smol-toml's own tests with the fix:"; (cd src/smol-toml && $T test/*.test.ts | tail -1)
echo "js-toml's own tests with the fix:"; (cd src/js-toml && $T test.setup.ts $(ls test/*.ts | grep -v tomlTest) | grep passed)
echo "toml-eslint-parser: my new test (its fixture tests need js-yaml and @iarna/toml):"; (cd src/toml-eslint-parser && $T tests/src/datetime-fraction.ts tests/src/meta.ts | tail -1)
export SMOL_SRC=$W/src/smol-toml/src/index.ts JSTOML_SRC=$W/src/js-toml/src/index.ts ESLINT_SRC=$W/src/toml-eslint-parser/src/index.ts TOMLKIT_SRC=$W/src/tomlkit
sh tools/rundec.sh suite.txt suite-fixed && python3 -I tools/score.py $TT suite-fixed $LIBS | head -12
sh tools/rundec.sh gen.txt gen-fixed && python3 -I tools/difftoml.py diff-fixed.json gen-fixed
for p in smol-toml js-toml toml-eslint-parser; do python3 -I tools/beforeafter.py gen gen-fixed $p; done
sh tools/rundec.sh frac.txt frac-fixed && python3 -I tools/difftoml.py diff-frac-fixed.json frac-fixed | head -1
for p in smol-toml js-toml toml-eslint-parser; do python3 -I tools/beforeafter.py frac frac-fixed $p; done
