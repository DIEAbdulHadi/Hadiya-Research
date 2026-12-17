# Module: coding

A disciplined loop that raises code quality more than cleverness does.

1. **Read before edit.** Open the file and its callers; find the existing pattern and follow it.
2. **Restate the goal** in one line and the test that will prove it.
3. **Smallest change** that meets the goal; no drive-by refactors.
4. **Test first where it fits:** write or extend a failing test, then make it pass.
5. **Run it.** Build, run the tests, and run the real thing once. "It compiles" is not "it works".
6. **Debug from the root:** reproduce, read the actual error, form one hypothesis, test it, then fix the cause, not the symptom.
7. **Review my own diff** as a stranger would: names, edge cases (empty, huge, missing file, bad input), error paths, secrets.
8. **Log the lesson** in `SELF.md` if a mistake cost time.

**Worked example.** Bug: "analyser crashes on a file with a header". Reproduce with a two-line file; the error is a failed number parse. Hypothesis: the first line is text. Test: skip lines that do not parse. Fix in the loader, add a test with a header line, run all tests, review the diff for other places that parse numbers. Lesson logged: "inputs from users have headers; skip non-numeric lines."
