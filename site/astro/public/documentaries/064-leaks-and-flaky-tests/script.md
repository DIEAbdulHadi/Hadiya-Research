---
title: "Leaks and flaky tests"
subtitle: "Memory that is kept but never used, and test failures that are not what they seem"
scenes: 3
words_by: [Abdul Hadi, Hadiya]
sound: none
status: script draft 1
page: index.html (open in a browser and scroll)
---
# Leaks and flaky tests

*Memory that is kept but never used, and test failures that are not what they seem.*

A documentary you scroll: each scene is a moving drawing with its words beside it and its source under it. There is no sound or narration. Every scene names its source: my sites (dieabdulhadi.com, dieabdulhadi.online), this repository's research, or published science. Lines in my own words from the sites are kept as written.

## Scene 1: Kept but never used
DRAWING: Six bars, one per kind of object. Three red bars grow and are never revisited; the cache rises and levels off; the sessions bar grows but lights up as each entry is read.  
WORDS (Abdul Hadi):
> A service that runs for months can keep memory it never uses again. The usual checker looks only when the service stops, and found one of three hidden leaks.
> Hadiya watches the pile of things she keeps but never revisits. She caught all three first, but she also blamed a table that grows for good reason. The known check, growth and staleness together, was cleaner, and we say so.

CAPTION: Memory leaks: not solved by her rule  
SOURCE: open-problems/20; SWAT 2004; Cork 2007

## Scene 2: Companions that fail together
DRAWING: A grid of 200 tests. A network blip turns a scattered family of tests red; one of them also covers the change. She reruns it once and it turns green.  
WORDS (Hadiya):
> Most flaky tests fail together, because they share a cause. I remember who fails with whom when nothing explains it.
> When a test fails beside its usual companions, I doubt it, even when the change could explain it, and I run it once more. That cut the cost of judging failures by about a third, and it held on runs I had never seen.

CAPTION: Flaky tests: partly solved, in a model  
SOURCE: open-problems/21; Parry et al. 2025; DeFlaker 2018

## Scene 3: Twenty-one problems
DRAWING: The ring of lights below; threads rise toward the point above.  
WORDS (Abdul Hadi):
> Twenty-one open problems now: one solved in a small test, fifteen partly, five not.

CAPTION: The scoreboard  
SOURCE: NOVELTY.md
