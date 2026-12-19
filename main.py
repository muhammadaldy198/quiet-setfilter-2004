"""Set-filter JSON cleanup, different mechanism class.

Counting Map program counts the final, prior rank
5449/8101 paid 5. The object-table candidate fails
a hidden edge: integer keys above 2^32-2 iterate in
insertion order, so max-safe ids can stay unsorted.
Typed-array key sort was exact but slower than
counting in whole-process bench. This rebuild is
set-filter: one filter pass keeps the first record
per id (Set.add returns the set, so the predicate
is true exactly on first sight), then one numeric
sort of survivors only. Negatives and max-safe ids
sort by value; empty input flows through.
"""

import os

PROGRAM = """// Keep the first record per id, sorted by numeric id.
const rows = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const seenIds = new Set();
// True exactly on first sight of an id: later duplicates,
// whatever data they carry, are filtered out here.
const firstRecords = rows.filter(
  row => !seenIds.has(row.id) && seenIds.add(row.id));
// Numeric comparator: negatives and max-safe ids sort
// by value, never as strings. Empty array stays empty.
firstRecords.sort((a, b) => a.id - b.id);
process.stdout.write(JSON.stringify(firstRecords));"""

MECHANISM = "set-filter first-wins, sort survivors only"
FLAW_AVOIDED = "object keys above 2^32-2 iterate insertion-ordered"


def main() -> None:
    """Write the program text, no trailing newline."""
    assert 1 <= len(PROGRAM) <= 1000 and PROGRAM.strip()
    assert "seenIds.add(row.id)" in PROGRAM and "a.id - b.id" in PROGRAM
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="") as h:
        h.write(PROGRAM)


if __name__ == "__main__":
    main()
