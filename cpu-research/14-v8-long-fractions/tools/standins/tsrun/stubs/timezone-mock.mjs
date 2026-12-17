// Stand-in for the timezone-mock development dependency: register/unregister do nothing, so the tests run in the
// machine's own time zone (UTC here). js-toml reads every date in UTC, so the mocked zones should not matter.
export default { register() {}, unregister() {} };
