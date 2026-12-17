# Reference implementation of Semantic Versioning 2.0.0, written from the
# spec's BNF and precedence rules (https://semver.org/spec/v2.0.0.html).
import re

IDCH = r"[0-9A-Za-z-]"
NUM = r"(?:0|[1-9][0-9]*)"
ALNUM = r"(?:[0-9]*[A-Za-z-][0-9A-Za-z-]*)"   # at least one non-digit
PRE_ID = r"(?:%s|%s)" % (ALNUM, NUM)
BUILD_ID = r"(?:%s+)" % IDCH                   # digits with leading zeros allowed
RX = re.compile(r"\A(%s)\.(%s)\.(%s)(?:-(%s(?:\.%s)*))?(?:\+(%s(?:\.%s)*))?\Z"
                % (NUM, NUM, NUM, PRE_ID, PRE_ID, BUILD_ID, BUILD_ID))

def parse(v):
    m = RX.match(v)
    if not m:
        return None
    pre = m.group(4).split(".") if m.group(4) is not None else []
    build = m.group(5).split(".") if m.group(5) is not None else []
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), pre, build)

def _cmp_id(a, b):
    an, bn = a.isdigit(), b.isdigit()
    if an and bn:
        a, b = int(a), int(b)
        return (a > b) - (a < b)
    if an:
        return -1          # numeric identifiers have lower precedence
    if bn:
        return 1
    return (a > b) - (a < b)   # ASCII order

def compare(x, y):
    a, b = parse(x), parse(y)
    if a is None or b is None:
        return None
    for i in range(3):
        if a[i] != b[i]:
            return (a[i] > b[i]) - (a[i] < b[i])
    pa, pb = a[3], b[3]
    if not pa and not pb:
        return 0
    if not pa:
        return 1
    if not pb:
        return -1
    for i in range(min(len(pa), len(pb))):
        c = _cmp_id(pa[i], pb[i])
        if c:
            return c
    return (len(pa) > len(pb)) - (len(pa) < len(pb))

if __name__ == "__main__":
    # The spec's own examples
    order = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
             "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0"]
    for i in range(len(order) - 1):
        assert compare(order[i], order[i + 1]) == -1, order[i]
    assert compare("1.0.0", "2.0.0") == -1 and compare("2.0.0", "2.1.0") == -1 and compare("2.1.0", "2.1.1") == -1
    assert compare("1.0.0+20130313144700", "1.0.0+exp.sha.5114f85") == 0
    for ok in ["1.9.0", "1.10.0", "1.0.0-0.3.7", "1.0.0-x.7.z.92", "1.0.0-x-y-z.--", "1.0.0-alpha+001",
               "1.0.0+21AF26D3----117B344092BD", "1.0.0-alpha.1"]:
        assert parse(ok), ok
    for bad in ["01.1.1", "1.01.1", "1.1", "1.1.1-01", "1.1.1-", "1.1.1+", "1.1.1-a..b", "v1.1.1", " 1.1.1", "1.1.1-a+b+c"]:
        assert parse(bad) is None, bad
    print("reference self-test passed")
