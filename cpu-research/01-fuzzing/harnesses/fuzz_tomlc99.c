/* Parse arbitrary bytes as TOML, then walk every key and read every value
   through each typed getter, so conversion code runs too. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "toml.h"
static void walk_arr(toml_array_t *a, int depth);
static void walk_tab(toml_table_t *t, int depth) {
  if (!t || depth > 64) return;
  for (int i = 0;; i++) {
    const char *k = toml_key_in(t, i);
    if (!k) break;
    toml_datum_t d;
    d = toml_string_in(t, k); if (d.ok) free(d.u.s);
    d = toml_int_in(t, k); d = toml_double_in(t, k); d = toml_bool_in(t, k);
    d = toml_timestamp_in(t, k); if (d.ok) free(d.u.ts);
    toml_raw_t r = toml_raw_in(t, k);
    if (r) { double x; char buf[64]; toml_rtod_ex(r, &x, buf, sizeof buf); }
    walk_tab(toml_table_in(t, k), depth + 1);
    walk_arr(toml_array_in(t, k), depth + 1);
  }
}
static void walk_arr(toml_array_t *a, int depth) {
  if (!a || depth > 64) return;
  int n = toml_array_nelem(a);
  toml_array_kind(a); toml_array_type(a);
  for (int i = 0; i < n; i++) {
    toml_datum_t d;
    d = toml_string_at(a, i); if (d.ok) free(d.u.s);
    d = toml_int_at(a, i); d = toml_double_at(a, i); d = toml_bool_at(a, i);
    d = toml_timestamp_at(a, i); if (d.ok) free(d.u.ts);
    walk_tab(toml_table_at(a, i), depth + 1);
    walk_arr(toml_array_at(a, i), depth + 1);
  }
}
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  char *s = malloc(size + 1);
  memcpy(s, data, size); s[size] = 0;
  char err[200];
  toml_table_t *t = toml_parse(s, err, sizeof err);
  walk_tab(t, 0);
  toml_free(t);
  free(s);
  return 0;
}
