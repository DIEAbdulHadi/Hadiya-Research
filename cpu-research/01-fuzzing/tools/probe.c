#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "toml.h"
int main(int c, char **v) {
  char err[200]; char *s = strdup(v[1]);
  toml_table_t *t = toml_parse(s, err, sizeof err);
  if (!t) { printf("REJECT: %s\n", err); return 0; }
  const char *k = toml_key_in(t, 0);
  toml_datum_t d;
  if ((d = toml_int_in(t, k)).ok) printf("int %lld\n", (long long)d.u.i);
  else if ((d = toml_double_in(t, k)).ok) printf("double %.17g\n", d.u.d);
  else if ((d = toml_string_in(t, k)).ok) printf("string len %zu\n", strlen(d.u.s));
  else if ((d = toml_timestamp_in(t, k)).ok) printf("timestamp y=%d m=%d d=%d h=%d z=%s\n", d.u.ts->year?*d.u.ts->year:-1, d.u.ts->month?*d.u.ts->month:-1, d.u.ts->day?*d.u.ts->day:-1, d.u.ts->hour?*d.u.ts->hour:-1, d.u.ts->z?d.u.ts->z:"-");
  else { toml_array_t *a = toml_array_in(t, k);
    if (a) { d = toml_int_at(a,0); if (d.ok) printf("array int %lld\n",(long long)d.u.i);
             else { d = toml_timestamp_at(a,0); printf("array ts ok=%d %d\n", d.ok, d.ok&&d.u.ts->day?*d.u.ts->day:-1);} }
    else printf("ACCEPTED but no typed getter succeeds (raw: %s)\n", toml_raw_in(t,k)?toml_raw_in(t,k):"null"); }
  return 0;
}
