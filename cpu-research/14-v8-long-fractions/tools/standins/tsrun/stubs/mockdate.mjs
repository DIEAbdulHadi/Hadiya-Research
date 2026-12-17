// Stand-in for the mockdate development dependency: set() freezes Date.now and new Date() at one instant.
const RealDate = Date; let fixed = null;
class MockDate extends RealDate {
  constructor(...a) { if (a.length === 0 && fixed !== null) super(fixed); else super(...a); }
  static now() { return fixed !== null ? fixed : RealDate.now(); }
}
export function set(d) { fixed = new RealDate(d).getTime(); globalThis.Date = MockDate; }
export function reset() { fixed = null; globalThis.Date = RealDate; }
export default { set, reset };
