#!/bin/sh
# One command: install the JS libraries at the versions I tested and run the survey of 3,000 timestamps.
# FIXED=1 also clones dayjs, joi and toml-node at the commits I patched, runs their tests before and after
# fixes/*.patch (through the stand-ins in tools/standins, because their test runners are development dependencies I
# did not install), and reruns the survey with the patched code. Needs Node 22.7 or later with npm.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W/src && cd $W
cp $HERE/package.json . && npm install -q --no-audit --no-fund
cp $HERE/tools/survey.mjs .
echo "Node $(node --version)"; TZ=UTC node survey.mjs ${N:-3000} ${SEED:-1}
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun with my patches."; exit 0; }
src() { [ -d src/$1 ] || git clone -q $2 src/$1; (cd src/$1 && git checkout -q -f $3 && git clean -qfd -e node_modules); }
src dayjs https://github.com/iamkun/dayjs.git 7e639f33c992332df1acc9aeba5b53be9d69def6
src joi https://github.com/hapijs/joi.git 7cfb3ce20017a4289f7efdcd8803625d4be889df
src toml-node https://github.com/BinaryMuse/toml-node.git 088fedf1885d0a6f92c0da3642a3be841e0b2196
# test stand-ins: jest/vitest-style globals and mockdate for dayjs; @hapi/lab, @hapi/code and ajv for joi
ln -sfn $W/node_modules src/dayjs/node_modules
J=$W/joi-nm; mkdir -p $J/@hapi $J/@standard-schema; echo '{"type": "commonjs"}' > $J/package.json
for p in address formula hoek pinpoint tlds topo; do ln -sfn $W/node_modules/@hapi/$p $J/@hapi/$p; done
ln -sfn $W/node_modules/@standard-schema/spec $J/@standard-schema/spec
cp -r $HERE/tools/standins/hapi/lab $HERE/tools/standins/hapi/code $J/@hapi/; cp -r $HERE/tools/standins/ajv $HERE/tools/standins/ajv-formats $J/
ln -sfn $J src/joi/node_modules
DJ="$(ls src/dayjs/test/*.test.js src/dayjs/test/plugin/*.test.js)"
echo "dayjs's own tests before the fix:"; (cd src/dayjs && sh $HERE/tools/runeach.sh $(echo "$DJ" | sed "s|src/dayjs/||") | tail -1)
echo "joi's date tests before the fix:"; (cd src/joi && node test/types/date.js 2>/dev/null | grep passed)
echo "toml-node's tests before the fix:"; (cd src/toml-node && node --test test/test_toml.js 2>&1 | grep -E "^# (pass|fail)")
(cd src/dayjs && git apply $HERE/fixes/dayjs-fractional-seconds.patch)
(cd src/joi && git apply $HERE/fixes/joi-long-fractions.patch)
(cd src/toml-node && git apply $HERE/fixes/toml-node-long-fractions.patch)
echo "dayjs's own tests with the fix:"; (cd src/dayjs && sh $HERE/tools/runeach.sh $(echo "$DJ" | sed "s|src/dayjs/||") | tail -1)
echo "joi's date tests with the fix:"; (cd src/joi && node test/types/date.js 2>/dev/null | grep passed)
echo "toml-node's tests with the fix:"; (cd src/toml-node && node --test test/test_toml.js 2>&1 | grep -E "^# (pass|fail)")
echo "Survey with the patched dayjs, joi and toml-node:"
TZ=UTC NODE_PATH=$W/node_modules DAYJS_SRC=$W/src/dayjs/src/index.js JOI_SRC=$W/src/joi TOMLNODE_SRC=$W/src/toml-node \
  node --no-warnings --import $HERE/tools/standins/tsrun/register.mjs survey.mjs ${N:-3000} ${SEED:-1}
