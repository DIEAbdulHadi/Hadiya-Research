# Minimal stand-in for the parts of pytest that a project's test files use (raises, mark.parametrize, mark.skip,
# xfail), so its tests can run without installing its development tools. Run with shim/run_tests.py.
import re, contextlib

class _Skip(Exception): pass
class _XFail(Exception): pass

@contextlib.contextmanager
def raises(exc, match=None):
    class Info: value = None
    info = Info()
    try:
        yield info
    except exc as e:
        info.value = e
        if match is not None and not re.search(match, str(e)):
            raise AssertionError(f"exception message {str(e)!r} does not match {match!r}")
        return
    raise AssertionError(f"DID NOT RAISE {exc}")

def xfail(reason=""): raise _XFail(reason)
def skip(reason=""): raise _Skip(reason)

class _Mark:
    def parametrize(self, names, values, **kw):
        if isinstance(names, str): names = [n.strip() for n in names.split(",")]
        def deco(f):
            f.__dict__.setdefault("_params", []).insert(0, (names, list(values)))
            return f
        return deco
    def skip(self, *a, **kw):
        def deco(f): f._skip = True; return f
        return deco if not (a and callable(a[0])) else deco(a[0])
    def xfail(self, *a, **kw):
        def deco(f): f._xfail = True; return f
        return deco if not (a and callable(a[0])) else deco(a[0])
mark = _Mark()
