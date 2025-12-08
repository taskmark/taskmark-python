# Known Parser Bugs

Found via test suite in `tests/data/parser.md`.

| Test Line | Bug Description |
|-----------|-----------------|
| 426 | Multiple `+project` tokens concatenate instead of last-wins |
| 452 | Backslash escapes `\\` inside quoted values broken |
| 466 | `#` in HTML entity `&#39;` parsed as tag (word boundary violation) |
| 512 | Escaped colon `\:` adds spurious space to title |
| 518 | Word boundary not enforced: `foo#notag` extracts `#notag` as tag |
| 523 | Adjacent tokens `@alice@bob` extracts both instead of just `@alice` |
| 531 | Escaped colon in URL `http\://` adds space |
| 536 | Estimate with zero/decimal `~0h`, `~0.5h`, `~.5h` crashes parser |
| 542 | Priority `(A)` extracted from anywhere, should only be after state |
| 555 | Unclosed quote keeps opening `"` in value |
| 574 | Whitespace in estimate `~2 h` crashes parser |
| 579 | Decimal estimate `~1.5h` crashes parser |
| 596 | Tab character in title crashes parser |
