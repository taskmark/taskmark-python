# TODO

Future enhancements for taskmark-python.

## Future Enhancements +taskmark-python

### Date Parsing and Serialization

Dates should be parsed flexibly and serialized consistently per-file.

**Parsing:**
- [ ] Use `dateparser` to parse any date format (ISO, natural language, localized) #enhancement
- [ ] Use frontmatter `locale` for parsing natural language dates and recurrence patterns #enhancement
- [ ] Use frontmatter `timezone` to create timezone-aware `pendulum` datetime objects #enhancement
- [ ] Store all dates in memory as `pendulum` datetime objects with timezone info #enhancement

**Serialization:**
- [ ] Default to ISO 8601 format (`YYYY-MM-DD`) when writing dates #enhancement
- [ ] If `locale` is set (without `date_format`), use locale's default date format #enhancement
- [ ] If `date_format` is set, use it (overrides locale default) #enhancement
- [ ] Frontmatter settings (`timezone`, `locale`, `date_format`) only apply to that file, not imported files #enhancement

**Example frontmatter:**
```yaml
---
timezone: America/New_York
locale: en_US           # Uses locale for parsing and defaults to locale date format
date_format: "%d/%m/%Y" # Optional: overrides locale default format
---
```
