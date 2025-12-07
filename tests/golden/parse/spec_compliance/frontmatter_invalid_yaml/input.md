---
timezone: America/New_York
locale: [invalid yaml - no closing bracket
---

# Spec Compliance: Invalid YAML Frontmatter

Per spec section 1.1: Invalid YAML MUST warn, MUST NOT fail parsing.
The file should continue to parse normally after the malformed frontmatter.

- [ ] Task should still parse correctly
- [x] Done task works too
