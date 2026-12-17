# 25. Content-negotiation libraries against RFC 9110 (Accept)

**Question:** A server reads the `Accept` header to choose which representation to send. RFC 9110 section 12.5.1
gives the rule: each available media type is matched by the most specific media range in the header, that range's
quality value (q, default 1) becomes the type's weight, and a weight of 0 means "not acceptable". Do the libraries
behind Express and Flask follow it?

**Answer:** No new bug. On every well-formed, unambiguous `Accept` header, negotiator (the engine behind Express's
`req.accepts`), WebOb and Werkzeug (Flask) all agree with the reference exactly: 15,727 of 15,727. Their only
differences from the reference, and from each other, are in two places the RFC does not define: how to treat an
invalid q-value (`q=abc`, `q=1.5`, `q=0.1234`), and which of two equally specific media ranges wins when a header
lists the same range twice with different weights. On those, WebOb takes the first and negotiator and Werkzeug take
the last; none is more correct than another.

## What I ran

| Library | Where it is used | Version | Scored by |
|---|---|---|---|
| negotiator | Express `req.accepts`, `accepts` | 1.1.0 | the ordered acceptable set it returns |
| WebOb `acceptable_offers` | Pyramid, Pylons | 1.8.11 | the (offer, q) pairs it returns |
| Werkzeug `MIMEAccept` | Flask | 3.1.9 | `quality(offer)` for each offer |
| accepts | Express (wraps negotiator) | 1.3.9 | run, not scored (returns one best pick) |

**Reference** (`tools/ref.py`): RFC 9110 section 12.5.1. It parses the `Accept` list, and for each offered media
type finds the most specific matching range (an exact `type/subtype` beats `type/*` beats `*/*`; among equally
specific ranges, more matching parameters is more specific), takes that range's q as the type's weight, and calls
the type acceptable iff the weight is above 0. It also knows the RFC 9110 section 12.4.2 qvalue grammar
(`0`, `0.000`-`0.999`, `1`, `1.000`; at most three digits), used only to tell well-formed headers apart.

**Inputs:** 20,000 generated `(Accept header, offers)` pairs (`tools/gen.py`, seed 1): media ranges of every
specificity, weights valid and invalid, parameters, OWS, and some duplicate ranges; offers are small sets of
concrete media types from the same vocabulary. Cases are classed as invalid-q (some q breaks the grammar),
ambiguous (an offer is matched by two equally specific ranges with different weights), or clean.

## Results

`results/run-N20000.txt`. The score is right / scored in each class.

| Library | all headers | valid-q headers | unambiguous headers |
|---|---|---|---|
| negotiator | 19,602 / 20,000 | 16,446 / 16,615 | **15,727 / 15,727** |
| WebOb | 17,436 / 20,000 | 16,615 / 16,615 | **15,727 / 15,727** |
| Werkzeug | 19,068 / 20,000 | 16,185 / 16,615 | **15,727 / 15,727** |

Every library is exact once the header is well-formed and unambiguous. The gaps in the first two columns are the two
undefined areas below, not negotiation faults.

## Every finding

**New bugs: none.** On all 15,727 unambiguous, valid-q headers, negotiator, WebOb and Werkzeug each return exactly
the reference's acceptable set and quality values. The precedence rule (most specific range sets the weight) and the
q=0 exclusion are implemented correctly by all three, including the cases that catch naive code: a specific range
with `q=0` excluding a type that a wider range would accept (`*/*;q=1, text/html;q=0`), and the reverse
(`text/*;q=0, text/html;q=1`).

**Undefined by the RFC, counted as differences (not bugs):**

- **Invalid q-values.** RFC 9110 fixes the sender's qvalue grammar but does not say what a recipient does with a
  bad one. WebOb drops a range whose q is out of range or has four or more digits (`q=1.5`, `q=0.1234`) and treats
  the rest strictly; negotiator and Werkzeug mostly clamp `q>1` to 1 and vary on `q=abc`. 3,385 of the 20,000
  headers carry such a q. The reference clamps to [0,1] and reads a non-numeric q as the default; that is one
  reading among several, so these cases are reported but not scored.
- **Duplicate / equally specific ranges.** When a header lists the same range twice with different weights
  (`*/*;q=0, */*`), the RFC does not say which wins. WebOb (like the reference) takes the first; negotiator and
  Werkzeug take the last. 888 valid-q headers are ambiguous this way. They are reported but not scored.

**Recorded, not scored:**

- **accepts** (Express) wraps negotiator and returns a single best pick rather than the acceptable set, so it is run
  but not scored here; it follows negotiator.
- **@hapi/accept** `mediaTypes(header)` returns the header's own ranges in preference order, not a negotiation
  against offered types, so it answers a different question and is not compared.
- **Accept-Encoding `identity`.** RFC 9110 section 12.5.3 makes `identity` acceptable by default unless excluded by
  `identity;q=0` or `*;q=0`. negotiator applies this (a bare `*;q=0` excludes `identity`); Werkzeug's generic
  `parse_accept_header` does not know the encoding-specific rule and gives `identity` quality 0 when it is not
  named. This is a documented limitation of a generic parser, not a negotiation fault, and encoding is a separate
  study if pursued.

## Limits

- One machine, Linux x64: Node 24 (negotiator 1.1.0, accepts 1.3.9), Python 3.13 (WebOb 1.8.11, Werkzeug 3.1.9).
- Only media-type negotiation (`Accept`) is scored. Accept-Charset, Accept-Encoding and Accept-Language share the
  weight grammar but have their own special rules; only the `identity` observation above is recorded.
- The reference encodes the two undefined areas with one reading each (clamp invalid q; first of equally specific
  ranges), used only to classify cases, never to score them.

## Run it

```sh
./run.sh                 # three libraries on 20,000 generated (Accept, offers) pairs
N=5000 SEED=2 ./run.sh   # a smaller, different sample
```

Needs Node 18+ with npm and Python 3.10+ with venv.

## Upstream status

Nothing to send: no new bug.
