# 20. Twelve IP address parsers against RFC 3986, RFC 4291 and RFC 5952

**Question:** IP address text is used for allow lists, logs and network checks, so a parser that reads a string
as the wrong address, or accepts a string that is not an address, can matter. Do the parsers in the standard
libraries of Python, Go, Rust, Ruby and Node, and the most used npm packages, read every valid IPv4 and IPv6 address
correctly, refuse everything else, and write IPv6 the canonical way?

**Answer:** The standard libraries of Python, Go and Rust, glibc's `inet_pton`, Node's `net.isIP`, is-ip and
ip-address read all 27,948 valid addresses right and accept no invalid string. The two bugs I found in other
parsers had both been reported in recent months: ipaddr.js 2.5.0 reads 380 valid addresses as other addresses
(fixed on its main branch, not released), and the IPAddr that ships with Ruby 3.3 refuses 94 valid addresses (fixed
in the ipaddr gem 1.3.2). One more finding, in a third library, is kept private until disclosure is decided.

## What I ran

| Parser | Version | Also tested |
|---|---|---|
| glibc `inet_pton` (through Python's socket module) | glibc 2.39 (Ubuntu 24.04) | |
| Python `ipaddress.ip_address` | 3.13.18 | |
| Go `net/netip.ParseAddr`, `net.ParseIP` | 1.24.7 | |
| Rust `std::net::IpAddr::from_str` | 1.97.0 | |
| Ruby `IPAddr.new` | ipaddr 1.2.6 (bundled with Ruby 3.3.6) | gem main 60490ac (1.3.2) |
| Node `net.isIP` | 22.23.5 | |
| is-ip | 5.0.1 | |
| ipaddr.js `parse`, and `isValid` then `parse` | 2.5.0 | main a129a2e (3.0.0) |
| ip-address `Address4` / `Address6` | 10.7.7 | |

**Reference** (`tools/ref.py`): the `IPv4address` and `IPv6address` rules of RFC 3986 section 3.2.2, which are the
RFC 4291 text form with dotted decimal that has no leading zeros, and RFC 5952 for the canonical IPv6 text (with the
IPv4-mapped form written in dotted decimal, as its section 5 says). On all 50,000 strings it agrees with glibc's
`inet_pton` on every one.

**Inputs** (`tools/gen.py`, seed 1): 50,000 distinct strings. Valid IPv4 and IPv6 addresses in every form the
grammar allows (every place for `::`, embedded IPv4, upper and lower case, leading zeros inside a group), and near
misses made by small edits: a leading zero in a dotted part, a part over 255, five hex digits, a group too many or
too few, a second `::`, a stray character, brackets, spaces, fewer than four dotted parts, octal and hex parts, and
zone IDs. 27,948 are valid, 18,430 are not, and 3,622 have a zone ID (`%`), which the grammar leaves out and I count
apart.

## Results

Full table: `results/scores-50000.txt`. Examples of each difference: `results/examples.txt`.

| Parser | Valid read right | Valid read as another address | Valid refused | Invalid accepted |
|---|---|---|---|---|
| glibc inet_pton | 27,948 | 0 | 0 | 0 |
| Python ipaddress | 27,948 | 0 | 0 | 0 |
| Go netip, Go net | 27,948 | 0 | 0 | 0 |
| Rust std | 27,948 | 0 | 0 | 0 |
| Node net.isIP, is-ip | 27,948 | (no bytes) | 0 | 0 |
| ip-address | 27,948 | 0 | 0 | 2 (with a prefix, by design) |
| Ruby IPAddr 1.2.6 / gem main | 27,854 / 27,948 | 0 | 94 / 0 | 1,255 / 1,262 (brackets and prefixes, by design) |
| ipaddr.js 2.5.0 / main | 27,568 / 27,948 | **380** / 0 | 0 | 1,949 (lenient IPv4, by design) |

## Every finding

**Known bugs found again (4):**

- **ipaddr.js 2.5.0** reads an IPv4-compatible address (`::9.1.1.9`, that is `::901:109`) as the IPv4-mapped
  `::ffff:9.1.1.9`. 380 valid strings get the wrong 16 bytes. Reported as #219 and fixed on main by #220 in
  November 2026 (version 3.0.0 in its package.json); npm still serves 2.5.0, which has the bug. Main reads all
  27,948 right.
- **Ruby IPAddr 1.2.6**, the version that ships with Ruby 3.3, refuses a valid address that starts with `::` and
  ends in dotted IPv4 when it has five groups in between (`::1:2:3:4:5:1.2.3.4`). 94 strings. Fixed by #136 in the
  ipaddr gem 1.3.2.
- **node-ip** 2.0.1's `isV6Format` says yes to strings that are not addresses, such as the empty string and `1`
  (7,072 invalid strings). Reported many times (#59, #67, #80, #135), still open.
- **Go netip** accepts a zone ID that contains `%` (`::1%en0%`), 656 strings. Reported as #71362, open.

**Recorded, not counted as bugs:**

- ipaddr.js `parse` and `isValid` accept the IPv4 forms of the old `inet_aton` (`1`, `1.1`, `0xf`, octal parts),
  and from main on read the same forms inside IPv6 (`::1.08.1.1`). Both are documented; `isValidFourPartDecimal` is
  the strict check.
- Ruby IPAddr accepts brackets (`[::1]`) and prefixes (`1.2.3.4/24`); ip-address accepts prefixes. Both by design.
- Ruby's ipaddr main still has the old colon limits in `IPSocket.valid_v6?`, which is only defined when the
  platform's socket library has no `AF_INET6`. I could not run that code path.
- Zone IDs: RFC 4007 leaves their text to each system. Python accepts a zone with a newline, NUL or trailing space
  (12 strings), ip-address accepts an empty zone (`::1%`, 222 strings), and Node and is-ip accept only simple ones.
- IPv6 text: glibc's `inet_ntop` and Ruby write IPv4-compatible addresses in dotted form (`::0.1.0.15`), Go's
  `net.IP.String` writes IPv4-mapped addresses as plain IPv4, and ip-address and ipaddr.js write IPv4-mapped
  addresses in hex. RFC 5952 recommends dotted decimal only for IPv4-mapped addresses. None of these changes the
  address.

## Limits

- Only the default parse calls. I did not test CIDR parsing, `isPrivate`-style range checks or URL host parsing.
- Node and is-ip only say yes or no, so for them a valid address read as another address cannot show up.
- One machine: glibc 2.39 on Ubuntu 24.04, Python 3.13, Go 1.24, Rust 1.97, Ruby 3.3, Node 22.

## Run it

```sh
./run.sh                 # all twelve parsers on 50,000 strings
MAIN=1 ./run.sh          # also ipaddr.js and Ruby ipaddr main
N=3000 MAIN=1 ./run.sh   # the same on 3,000 strings, about 10 seconds after the first build
```

Needs Python 3.10+, Node 22+ with npm, Go 1.24+, cargo, Ruby 3 and git.

## Upstream status

The known bugs are already reported. Nothing of mine has been sent yet.
