/* Compile arbitrary bytes as a math expression with two bound variables
   and a closure, then evaluate it. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "tinyexpr.h"
static double add2(double a, double b) { return a + b; }
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  char *s = malloc(size + 1);
  memcpy(s, data, size); s[size] = 0;
  double x = 1.5, y = -2;
  te_variable vars[] = {{"x", &x}, {"y", &y}, {"add", add2, TE_FUNCTION2}};
  int err;
  te_expr *e = te_compile(s, vars, 3, &err);
  if (e) { te_eval(e); te_free(e); }
  te_interp(s, &err);
  free(s);
  return 0;
}
