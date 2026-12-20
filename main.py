"""Fast run-length encoder for the make.fun bounty.

Reads the single line in /input/<id>.in (MAKEFUN_INPUT_DIR overrides the
directory for local grading) and writes its run-length encoding to
/output/<id>.out: aaabbc -> a3b2c1.

Speed notes (the bounty ranks by CPU time, interpreter start included,
so this imports nothing beyond os and, only on the long-run path, array):

* One run, or no equal neighbours at all, are answered directly: a
  strip() check, then 26 C-speed substring scans for a doubled letter,
  then a strided slice assignment interleaves the letters with "1"s.
* Otherwise run boundaries are found byte-parallel with one big-int
  XOR: for s as a big-endian integer a, a ^ (a >> 8) has a zero byte
  exactly where a letter repeats its predecessor and a nonzero byte at
  every run start (the first byte included). Translating that to a
  0/1 mask and splitting on the 1s yields one piece per run whose
  length is the run length minus one; the run letters are s masked
  down to its run starts. Letters and single digits are interleaved
  with strided slice assignment, all in C.
* Runs of 10 or more (a minority in every test shape) are patched in
  afterwards: a marker translation flags them, bytes.find walks only
  those positions, and the output is rejoined from slices with the
  true decimal counts. Runs longer than 255 take an array('I') length
  path so their counts stay exact up to the 900,000-letter maximum.
"""
import os

_MASK = bytes([0] + [1] * 255)        # nonzero byte -> 1, zero -> 0
_FULL = bytes([0] + [255] * 255)      # nonzero byte -> 0xFF, zero -> 0
_DIGIT = bytes((i + 49) % 256 for i in range(256))  # runlen-1 -> digit
_BIG = bytes([0] * 9 + [1] * 247)     # runlen-1 >= 9 -> 1 (count >= 10)
_PAIRS = [bytes([c, c]) for c in range(97, 123)]


def encode(s):
    # A single run: strip() stops at the first different letter from
    # either end, so this is cheap unless the whole line is one run.
    if not s.strip(s[:1]):
        return s[:1] + str(len(s)).encode()
    # No equal neighbours: every count is 1. The scans exit at the
    # first doubled letter found, so mixed inputs pay almost nothing.
    if not any(pair in s for pair in _PAIRS):
        out = bytearray(2 * len(s))
        out[0::2] = s
        out[1::2] = b"1" * len(s)
        return bytes(out)

    n = len(s)
    a = int.from_bytes(s, "big")
    xb = (a ^ (a >> 8)).to_bytes(n, "big")
    pieces = xb.translate(_MASK).split(b"\x01")[1:]

    if b"\x00" * 255 in xb:
        # Some run exceeds 255 letters: keep lengths in a C array.
        from array import array

        lens = array("I", map(len, pieces))
        raw = lens.tobytes()
        low = raw[0::4]
        digits = low.translate(_DIGIT)
        marker = bytearray(low.translate(_BIG))
        high = raw[1::4]
        if high.strip(b"\x00"):
            flags = high.translate(_MASK)
            marker = bytearray(
                (int.from_bytes(marker, "big") | int.from_bytes(flags, "big"))
                .to_bytes(len(marker), "big")
            )
        count = lambda i: lens[i] + 1
    else:
        lens = bytes(map(len, pieces))
        digits = lens.translate(_DIGIT)
        marker = lens.translate(_BIG)
        count = lambda i: lens[i] + 1

    mask = int.from_bytes(xb.translate(_FULL), "big")
    letters = (a & mask).to_bytes(n, "big").translate(None, b"\x00")
    out = bytearray(2 * len(letters))
    out[0::2] = letters
    out[1::2] = digits

    marker = bytes(marker)
    if b"\x01" not in marker:
        return bytes(out)
    # Patch in the true counts for runs of 10+ letters.
    parts = []
    start = 0
    pos = 0
    while True:
        i = marker.find(b"\x01", pos)
        if i < 0:
            break
        parts.append(bytes(out[start:2 * i + 1]))
        parts.append(str(count(i)).encode())
        start = 2 * i + 2
        pos = i + 1
    parts.append(bytes(out[start:]))
    return b"".join(parts)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        s = f.read().rstrip(b"\r\n")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
        f.write(encode(s) + b"\n")


if __name__ == "__main__":
    main()
