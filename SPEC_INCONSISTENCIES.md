# Specification Inconsistencies

This document tracks inconsistencies between [taskmark-spec](../taskmark-spec) and the taskmark-python implementation.

## Critical Issues

### 1. Positional Date Order in Done Tasks

**Spec (Lines 382-390, 426):**
```markdown
- [x] (C) 2366-03-09 2366-03-10 Test at warp 5
```
Order: `[x] (priority) (planned_date) (done_date) (title)`

**Implementation ([_types.py:254-263](src/taskmark/_types.py#L254-L263)):**
Outputs dates before priority, and uses `planned:` as key-value instead of positional.

---

### 2. Incomplete Escape Sequence Support

**Spec (Section 2.5, Lines 121-131):**
| Character | Escape |
|-----------|--------|
| `@` | `\@` |
| `+` | `\+` |
| `#` | `\#` |
| `:` | `\:` |
| `\` | `\\` |
| `"` | `\"` |
| `'` | `\'` |

**Implementation ([grammar.lark:57](src/taskmark/grammar.lark#L57)):**
```lark
ESCAPED.3: /\S*\\[@#+]\S*/
```
Only supports `\@`, `\#`, `\+`. Missing: `\:`, `\\`, `\"`, `\'`

---

### 3. Assignees in Headers Not in Spec

**Spec (Section 5.1, Line 238):**
> All headers MAY include metadata (projects, tags, key-value pairs).

**Implementation ([_transformer.py:199-200](src/taskmark/_transformer.py#L199-L200)):**
Accepts `@user` in headings, but spec only mentions `+projects`, `#tags`, and `key:value`.

---

## Major Issues

### 4. Planned Date Output Format

**Spec:** Planned date is positional (position 3, after priority).

**Implementation ([_types.py:282-283](src/taskmark/_types.py#L282-L283)):**
Outputs as `planned:date` key-value field instead of positional.

---

### 5. Dual Recurrence Field Names

**Spec (Section 4.1, Line 179):** Only documents `repeat:` pattern.

**Implementation ([_transformer.py:149-150](src/taskmark/_transformer.py#L149-L150)):**
```python
elif key in ("recur", "repeat"):
```
Accepts both `recur:` and `repeat:` without documentation.

---

### 6. Natural Language Dates Not Implemented

**Spec (Section 11.1, Lines 489-491):**
> Natural language → datetime | dateparser | Latest

**Implementation:** No dateparser integration. Only ISO 8601 format dates are supported.

---

### 7. Frontmatter Timezone/Locale Not Applied

**Spec (Section 1.1, Lines 20-40):**
> Apply `locale` and `timezone` to all subsequent date/time parsing.

**Implementation ([_types.py:348-352](src/taskmark/_types.py#L348-L352)):**
Frontmatter is parsed and stored but values are not applied to date parsing.

---

### 8. Invalid Dates Accepted

**Spec (Section 2.3, Lines 102-108):**
> Malformed date: Warn at file:line, ignore field.

**Implementation:** `2025-13-45` (invalid month/day) is accepted as `planned_date` instead of being ignored with a warning.

---

### 9. Empty Titles Allowed

**Spec (Section 2.2, Line 65):**
> Description: 1-unlimited chars (required)

**Implementation:** Empty titles are allowed. Test `parse/edge_cases/empty_title/` confirms this behavior.

---

## Minor Issues

### 10. Quoted Recurrence Patterns

**Spec (Section 10.2, Line 428):**
```markdown
- [ ] Task repeat:"weekdays at 9am"
```

**Implementation:** No tests for quoted natural language recurrence patterns.

---

### 11. Version Numbers in Projects

**Spec (Section 2.2, Line 67):**
> Project: `+name[/sub]` with chars `a-zA-Z0-9_-/`

**Implementation ([grammar.lark:43](src/taskmark/grammar.lark#L43)):**
```lark
PROJECT: /\+[\w\/.-]+/
```
Allows `.` for version numbers like `+app/v1.2.3`, but spec doesn't mention this.

---

### 12. Provenance Fields Undocumented

**Spec:** No mention of tracking inheritance source.

**Implementation ([_types.py:66-73](src/taskmark/_types.py#L66-L73)):**
Adds `explicit_*` and `inherited_*` prefixed fields for provenance tracking.

---

## Golden Tests

Tests have been added in `tests/golden/parse/spec_compliance/` and `tests/golden/mutate/spec_compliance/` to document and verify these inconsistencies.

### Failing Tests (12) - Require Implementation Fixes

| Test | Issue |
|------|-------|
| `parse/spec_compliance/escape_colon` | `\:` escape not supported |
| `parse/spec_compliance/escape_backslash` | `\\` escape not supported |
| `parse/spec_compliance/escape_quotes` | `\"` and `\'` escapes not working correctly |
| `parse/spec_compliance/escape_mixed` | Combined escape sequences fail |
| `parse/spec_compliance/invalid_date_warning` | Invalid dates accepted without warning |
| `parse/spec_compliance/date_validation_edge_cases` | Feb 29 non-leap, Apr 31, etc. accepted |
| `parse/spec_compliance/empty_title_error` | Empty titles allowed without warning |
| `parse/spec_compliance/empty_title_with_metadata` | Tasks with only metadata but no title |
| `parse/spec_compliance/datetime_with_time` | `due:2024-03-15T09:00` not parsed |
| `mutate/spec_compliance/positional_date_output` | Wrong date order in output |
| `mutate/spec_compliance/done_task_date_order` | Done task outputs `planned:` not positional |
| `mutate/spec_compliance/priority_date_order` | Priority placed after done_date |

### Passing Tests (9) - Document Current Behavior

| Test | Documents |
|------|-----------|
| `parse/spec_compliance/positional_date_order` | Parsing of positional dates works |
| `parse/spec_compliance/assignees_in_headers` | `@user` in headers works (undocumented) |
| `parse/spec_compliance/recur_alias` | `recur:` alias works (undocumented) |
| `parse/spec_compliance/quoted_recurrence` | `repeat:"pattern"` works |
| `parse/spec_compliance/frontmatter_timezone` | Frontmatter parsed (not applied) |
| `parse/spec_compliance/frontmatter_locale_dates` | Locale in frontmatter parsed |
| `parse/spec_compliance/version_project` | `+app/v1.2.3` works (undocumented `.`) |
| `parse/spec_compliance/natural_language_dates` | `due:"next friday"` stored as-is |
| `mutate/spec_compliance/recurrence_output_format` | Recurrence output works |

---

## Summary

| # | Issue | Severity | Test Status | Action Needed |
|---|-------|----------|-------------|---------------|
| 1 | Positional date order | Critical | PASS (parse) / FAIL (output) | Fix output in _types.py |
| 2 | Incomplete escaping (`\:`, `\\`, `\"`, `\'`) | Critical | FAIL | Add to grammar |
| 3 | Assignees in headers | Critical | PASS | Update spec or remove |
| 4 | Planned date as key-value | Major | FAIL | Fix implementation |
| 5 | Dual recurrence names | Major | PASS | Document in spec |
| 6 | No dateparser | Major | PASS (stored as-is) | Implement or update spec |
| 7 | Frontmatter unused | Major | PASS | Implement or update spec |
| 8 | Invalid dates accepted | Major | FAIL | Add validation |
| 9 | Empty titles allowed | Major | FAIL | Add validation or update spec |
| 10 | Quoted recurrence | Minor | PASS | Already works |
| 11 | Version in projects | Minor | PASS | Update spec |
| 12 | Provenance fields | Minor | N/A | Document in spec |
| 13 | DateTime with T separator | Major | FAIL | Add to grammar |
