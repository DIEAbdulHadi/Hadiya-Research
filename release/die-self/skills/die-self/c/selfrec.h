/* selfrec.h - read and write the forecast track record kept in SELF.md.
 * Record lines live under "## Track record" as:
 *   - date | claim | p | resolves | outcome      (outcome: 1, 0 or ? while open)
 * C99 + standard library, no network. Dudekula Abdul Hadi, MIT licence. */
#ifndef FS_SELFREC_H
#define FS_SELFREC_H
#include "foresight.h"
/* append one forecast (outcome "1", "0" or "?"); returns 0, or -1 if the file cannot be opened */
int fs_self_add(const char *path, const char *date, const char *claim, double p, const char *resolves, const char *outcome);
/* score every resolved forecast into sb; returns the number scored, or -1 if the file is missing */
int fs_self_score(const char *path, fs_scorebook *sb, int *open_count);
/* rewrite the "## Calibration" section from sb; returns 0 or -1 */
int fs_self_write_calibration(const char *path, const fs_scorebook *sb);
#endif
