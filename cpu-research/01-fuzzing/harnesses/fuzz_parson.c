/* Parse arbitrary bytes as JSON (plain and with comments), serialise the
   result, and parse the serialised text again: it must parse and compare
   equal to the first value. A mismatch is reported as a crash. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "parson.h"
static void roundtrip(JSON_Value *v) {
  if (!v) return;
  char *out = json_serialize_to_string(v);
  char *pretty = json_serialize_to_string_pretty(v);
  if (out) {
    JSON_Value *v2 = json_parse_string(out);
    if (!v2 || !json_value_equals(v, v2)) __builtin_trap();
    json_value_free(v2);
  }
  json_free_serialized_string(out);
  json_free_serialized_string(pretty);
  JSON_Value *c = json_value_deep_copy(v);
  if (c && !json_value_equals(v, c)) __builtin_trap();
  json_value_free(c);
}
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  char *s = malloc(size + 1);
  memcpy(s, data, size); s[size] = 0;
  JSON_Value *v = json_parse_string(s); roundtrip(v); json_value_free(v);
  v = json_parse_string_with_comments(s); roundtrip(v); json_value_free(v);
  free(s);
  return 0;
}
