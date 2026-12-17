# Reference for RFC 6265 section 5.1.1, "Parse a cookie-date". Returns a UTC timestamp (seconds since epoch, int) or
# None if the algorithm fails. The algorithm: split on delimiter bytes, then for each date-token set the first of
# time / day-of-month / month / year that matches its production (leading digits, rest non-digit), apply the
# 2-digit-year rule, range-check, and build the UTC time. Leap-second 60 is rejected here (the RFC allows second
# <= 59; it mentions 60/61 for leap seconds in the non-normative note, which we record separately).
import re, calendar
MONTHS = {m: i + 1 for i, m in enumerate(["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"])}
def _is_delim(ch):
    o = ord(ch)
    return o == 0x09 or 0x20 <= o <= 0x2F or 0x3B <= o <= 0x40 or 0x5B <= o <= 0x60 or 0x7B <= o <= 0x7E
def _tokens(s):
    toks, cur = [], []
    for ch in s:
        if _is_delim(ch):
            if cur: toks.append("".join(cur)); cur = []
        else:
            cur.append(ch)
    if cur: toks.append("".join(cur))
    return toks
TIME = re.compile(r'^(\d{1,2}):(\d{1,2}):(\d{1,2})(?:\D.*)?$')
NUM = re.compile(r'^(\d{1,2})(?:\D.*)?$')
YEAR = re.compile(r'^(\d{2,4})(?:\D.*)?$')
def parse(s):
    found_time = found_dom = found_month = found_year = False
    hh = mm = ss = dom = month = year = None
    for tok in _tokens(s):
        if not found_time:
            m = TIME.match(tok)
            if m:
                hh, mm, ss = int(m[1]), int(m[2]), int(m[3]); found_time = True; continue
        if not found_dom:
            m = NUM.match(tok)
            if m:
                dom = int(m[1]); found_dom = True; continue
        if not found_month:
            key = tok[:3].lower()
            if key in MONTHS:
                month = MONTHS[key]; found_month = True; continue
        if not found_year:
            m = YEAR.match(tok)
            if m:
                year = int(m[1]); found_year = True; continue
    if not (found_time and found_dom and found_month and found_year): return None
    if 70 <= year <= 99: year += 1900
    elif 0 <= year <= 69: year += 2000
    if dom < 1 or dom > 31: return None
    if year < 1601: return None
    if hh > 23 or mm > 59 or ss > 59: return None
    # build UTC; the RFC constructs the date with these fields. A day-of-month beyond the month's length
    # (e.g. 31 Feb) has no valid calendar date; we fail, and record that implementations differ.
    import datetime
    try:
        dt = datetime.datetime(year, month, dom, hh, mm, ss, tzinfo=datetime.timezone.utc)
    except ValueError:
        return None
    return int(dt.timestamp())
