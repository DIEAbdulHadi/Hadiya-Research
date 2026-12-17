/* Feed arbitrary bytes to the request, response and header parsers, and
   through the chunked decoder, also split at a fuzzer-chosen point to test
   the incremental (last_len) path. */
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "picohttpparser.h"
int LLVMFuzzerTestOneInput(const uint8_t *data, size_t size) {
  if (size < 1) return 0;
  size_t cut = data[0] % (size); data++; size--;
  char *b = malloc(size ? size : 1); memcpy(b, data, size);
  const char *m, *p, *msg; size_t ml, pl, msgl, nh; int mv, st;
  struct phr_header h[32];
  nh = 32; phr_parse_request(b, size, &m, &ml, &p, &pl, &mv, h, &nh, 0);
  nh = 32; if (phr_parse_request(b, cut, &m, &ml, &p, &pl, &mv, h, &nh, 0) == -2) {
    nh = 32; phr_parse_request(b, size, &m, &ml, &p, &pl, &mv, h, &nh, cut); }
  nh = 32; phr_parse_response(b, size, &mv, &st, &msg, &msgl, h, &nh, 0);
  nh = 32; phr_parse_headers(b, size, h, &nh, 0);
  struct phr_chunked_decoder d; memset(&d, 0, sizeof d); d.consume_trailer = 1;
  char *c = malloc(size ? size : 1); memcpy(c, data, size);
  size_t n1 = cut, n2 = size - cut;
  ssize_t r = phr_decode_chunked(&d, c, &n1);
  if (r == -2 && n2) { char *c2 = malloc(n2); memcpy(c2, data + cut, n2); phr_decode_chunked(&d, c2, &n2); free(c2); }
  free(c); free(b);
  return 0;
}
