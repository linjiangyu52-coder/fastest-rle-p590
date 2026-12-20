# Fastest Run-Length Encoder

[![make.fun competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/linjiangyu52-coder/fastest-rle-p590/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/linjiangyu52-coder/fastest-rle-p590/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for the make.fun competition
[Fastest Run-Length Encoder](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58):
a Python 3.13 program that reads one line of lowercase letters from
`/input/<id>.in` and writes its run-length encoding to
`/output/<id>.out` (`aaabbc` becomes `a3b2c1`), ranked by CPU time
among entries that pass every hidden test.

How it stays fast, in one paragraph: single-run and no-equal-neighbour
inputs are answered directly; otherwise run boundaries are found
byte-parallel with one big-int XOR (`a ^ (a >> 8)` is zero exactly
where a letter repeats its predecessor), a translated 0/1 mask splits
into one piece per run, and letters plus single digits are interleaved
with strided slice assignment — all C-speed passes, no per-letter
Python loop. Runs of 10 or more are patched in afterwards, and runs
longer than 255 take an `array('I')` length path, so counts stay exact
up to the 900,000-letter maximum. It imports nothing beyond `os` (and
`array` only on the long-run path), because interpreter start counts.

Run it the way the grader does:

```sh
MAKEFUN_INPUT_DIR=/input MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

MIT licensed; see `LICENSE`.
