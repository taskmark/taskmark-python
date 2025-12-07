---
timezone: America/New_York
locale: en_US
date_format: "%Y-%m-%d"
custom_field: this should be ignored
another_unknown: also ignored
nested:
  deeply: very ignored
---

# Spec Compliance: Unknown Frontmatter Fields

Per spec section 1.1: Unknown fields MUST be ignored.
Only timezone, locale, and date_format are recognized.

- [ ] Task after frontmatter with unknown fields
