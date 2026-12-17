# Reference RFC 3339 (section 5.6 grammar and 5.7 restrictions) date-time parser.
# Returns None for invalid input, else (utc_epoch_ns_truncated, offset_minutes, flags).
import re

RX = re.compile(r"\A(\d{4})-(\d{2})-(\d{2})[Tt](\d{2}):(\d{2}):(\d{2})(?:\.(\d+))?(?:([Zz])|([+-])(\d{2}):(\d{2}))\Z", re.ASCII)  # ASCII digits only

def leap(y):
    return y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)

def days_in(y, m):
    return [31, 29 if leap(y) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1]

def days_from_civil(y, m, d):
    # days since 1970-01-01 (proleptic Gregorian), Howard Hinnant's algorithm
    y -= m <= 2
    era = (y if y >= 0 else y - 399) // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468

def parse(s):
    m = RX.match(s)
    if not m:
        return None
    y, mo, d, h, mi, se = (int(m.group(i)) for i in range(1, 7))
    frac = m.group(7) or ""
    if not (1 <= mo <= 12 and 1 <= d <= days_in(y, mo) and h <= 23 and mi <= 59 and se <= 60):
        return None
    if m.group(8):
        off = 0
    else:
        oh, om = int(m.group(10)), int(m.group(11))
        if oh > 23 or om > 59:
            return None
        off = (oh * 60 + om) * (1 if m.group(9) == "+" else -1)
    flags = []
    if se == 60:
        flags.append("leap-second")
    if len(frac) > 9:
        flags.append("more-than-9-fraction-digits")
    if s[10] == "t" or s.endswith("z"):
        flags.append("lowercase")
    ns_frac = int((frac + "000000000")[:9]) if frac else 0
    secs = days_from_civil(y, mo, d) * 86400 + h * 3600 + mi * 60 + min(se, 59) - off * 60
    # a leap second is counted as :59 plus one more second
    ns = secs * 10**9 + ns_frac + (10**9 if se == 60 else 0)
    return (ns, off, flags)

if __name__ == "__main__":
    assert parse("1985-04-12T23:20:50.52Z")[0] == 482196050520000000
    assert parse("1996-12-19T16:39:57-08:00")[0] == 851042397000000000
    assert parse("1990-12-31T23:59:60Z") is not None
    assert parse("1990-12-31T15:59:60-08:00") is not None
    assert parse("1937-01-01T12:00:27.87+00:20")[0] == -1041337172130000000
    for bad in ["1985-04-12T23:20:50.Z", "1985-02-29T00:00:00Z", "1985-04-12 23:20:50Z", "1985-04-12T24:00:00Z",
                "1985-04-12T23:20:50+24:00", "1985-04-12T23:20Z", "85-04-12T23:20:50Z", "1985-04-12T23:20:50"]:
        assert parse(bad) is None, bad
    print("reference self-test passed")
