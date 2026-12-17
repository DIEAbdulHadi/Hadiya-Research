// Stand-in for the two p-event calls node-cbor's tests make (p-event is a development dependency I did not install).
'use strict';
function pEvent(emitter, event) {
  return new Promise((res, rej) => {
    const ok = (v) => { emitter.off('error', bad); res(v); };
    const bad = (e) => { emitter.off(event, ok); rej(e); };
    emitter.once(event, ok); emitter.once('error', bad);
  });
}
pEvent.iterator = function (emitter, event, opts = {}) {
  const queue = [], waiters = []; let done = false, err = null;
  const push = (v) => { if (waiters.length) waiters.shift().res({ value: v, done: false }); else queue.push(v); };
  const end = () => { done = true; while (waiters.length) waiters.shift().res({ value: undefined, done: true }); };
  emitter.on(event, push);
  for (const r of opts.resolutionEvents || []) emitter.once(r, end);
  emitter.once('error', (e) => { err = e; while (waiters.length) waiters.shift().rej(e); });
  return { [Symbol.asyncIterator]() { return this; },
    next() {
      if (queue.length) return Promise.resolve({ value: queue.shift(), done: false });
      if (err) return Promise.reject(err);
      if (done) return Promise.resolve({ value: undefined, done: true });
      return new Promise((res, rej) => waiters.push({ res, rej }));
    } };
};
module.exports = pEvent;
module.exports.pEvent = pEvent;
