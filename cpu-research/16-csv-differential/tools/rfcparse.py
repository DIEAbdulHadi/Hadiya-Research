# Strict RFC 4180 reader used as the judge of writer output. Records end with CRLF or LF (one style per file is not
# required); a field is either quoted ("..." with "" for a quote, anything else inside) or unquoted (no comma, quote,
# CR or LF). A final line break is optional. Raises ValueError on anything else.
def parse(t):
    rows, row, i, n = [], [], 0, len(t)
    if n == 0: return []
    while True:
        if i < n and t[i] == '"':
            j = i + 1; buf = []
            while True:
                if j >= n: raise ValueError("unclosed quote")
                if t[j] == '"':
                    if j + 1 < n and t[j + 1] == '"': buf.append('"'); j += 2; continue
                    j += 1; break
                buf.append(t[j]); j += 1
            row.append("".join(buf)); i = j
        else:
            j = i
            while j < n and t[j] not in ',"\r\n': j += 1
            if j < n and t[j] in '"\r' and not t.startswith("\r\n", j): raise ValueError(f"bad character {t[j]!r} in unquoted field at {j}")
            row.append(t[i:j]); i = j
        if i == n: rows.append(row); return rows
        if t[i] == ",": i += 1; continue
        if t.startswith("\r\n", i): i += 2
        elif t[i] == "\n": i += 1
        else: raise ValueError(f"unexpected {t[i]!r} after field at {i}")
        rows.append(row); row = []
        if i == n: return rows
