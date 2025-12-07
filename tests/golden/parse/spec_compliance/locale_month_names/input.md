---
locale: en
date_format: "%d %B %Y"
---

# Parse Test: Locale Month Names

Tests that frontmatter locale/date_format are parsed correctly.
The dates in tasks are still parsed as ISO - locale only affects OUTPUT.

- [ ] Task with planned date planned:2024-11-15
- [x] Task with both dates planned:2024-11-10 done:2024-11-20
- [ ] Task without date due:2024-12-25
