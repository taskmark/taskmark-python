# Date Format Refactoring Plan

## Problem

1. **Positional dates break with localized formats** - Dates like "15 November 2024" contain spaces and can't be parsed reliably at the start of task titles
2. **No distinction between date-only and datetime formats** - Current `date_format` is used for both, but they need different formatting
3. **Round-trip parsing fails** - Localized dates output by mutation can't be parsed back

## Solution Overview

1. Split `date_format` into `date_format` and `datetime_format`
2. Remove positional dates (planned/done at start of title) - use `planned:` and `done:` key:value instead
3. Require quotes for date values containing spaces

---

## Part 1: Split date_format and datetime_format

### Frontmatter Fields

| Field | Purpose | Example |
|-------|---------|---------|
| `date_format` | Date-only fields | `%d %B %Y` → "15 November 2024" |
| `datetime_format` | DateTime fields with time | `%d %B %Y %H:%M` → "15 November 2024 14:30" |

### Fallback Behavior

| Scenario | Date Output | DateTime Output |
|----------|-------------|-----------------|
| Neither set | ISO `YYYY-MM-DD` | ISO `YYYY-MM-DDTHH:MM` |
| Only `date_format` | Use `date_format` | Use `date_format` + `THH:MM` |
| Only `datetime_format` | Strip time from `datetime_format` | Use `datetime_format` |
| Both set | Use `date_format` | Use `datetime_format` |

### Implementation

**File: `_types.py`**
```python
@dataclass
class Frontmatter:
    timezone: str | None = None
    locale: str | None = None
    date_format: str | None = None
    datetime_format: str | None = None  # NEW
```

**File: `_parser.py`**
```python
frontmatter = Frontmatter(
    timezone=data.get("timezone"),
    locale=data.get("locale"),
    date_format=data.get("date_format"),
    datetime_format=data.get("datetime_format"),  # NEW
)
```

**File: `_dates.py`**
- Update `format_date()` to check if value has time component
- Use `datetime_format` when time present, `date_format` otherwise

---

## Part 2: Remove Positional Dates

### Current Syntax (REMOVE)

```markdown
- [x] 2024-03-15 2024-03-20 Task title
- [x] 15 November 2024 20 November 2024 Task title  # BROKEN - spaces
```

### New Syntax (key:value only)

```markdown
- [x] Task title planned:2024-03-15 done:2024-03-20
- [x] Task title planned:"15 November 2024" done:"20 November 2024"
```

### Implementation

**File: `grammar.lark`**
```diff
- DATE_POSITION: /\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?(?:[+-]\d{2}:\d{2})?)?/
```
Remove the `DATE_POSITION` token entirely.

**File: `_transformer.py`**
```diff
- elif kind == "date_position":
-     if planned_date is None:
-         planned_date = item[1]
-     elif done_date is None:
-         done_date = item[1]
```
Remove positional date handling - `planned` and `done` come via `KEYVALUE`/`KEYVALUE_QUOTED`.

**File: `_types.py` - `to_markdown_line()`**
- Always serialize `planned_date` as `planned:value` or `planned:"value"`
- Always serialize `done_date` as `done:value` or `done:"value"`
- Quote if value contains spaces

---

## Part 3: Quote Dates with Spaces

### Quoting Rules

| Format | Contains Space | Output |
|--------|---------------|--------|
| `2024-03-15` | No | `planned:2024-03-15` |
| `15/03/2024` | No | `planned:15/03/2024` |
| `15 November 2024` | Yes | `planned:"15 November 2024"` |
| `15 de novembro de 2024` | Yes | `planned:"15 de novembro de 2024"` |

### Implementation

**File: `_types.py` - `to_markdown_line()`**
```python
def _format_keyvalue(key: str, value: str) -> str:
    """Format a key:value pair, quoting if value has spaces."""
    if " " in value:
        # Escape any quotes in value
        escaped = value.replace('"', '\\"')
        return f'{key}:"{escaped}"'
    return f"{key}:{value}"
```

---

## Implementation Steps

### Step 1: Add datetime_format to Frontmatter
- [ ] Update `Frontmatter` dataclass
- [ ] Update `_extract_frontmatter()` to parse it
- [ ] Update `format_date()` to use it when time present

### Step 2: Update to_markdown serialization
- [ ] Add `_format_keyvalue()` helper for quoting
- [ ] Change `planned_date` output from positional to `planned:value`
- [ ] Change `done_date` output from positional to `done:value`

### Step 3: Remove positional date parsing
- [ ] Remove `DATE_POSITION` from grammar
- [ ] Remove `date_position` handling from transformer
- [ ] Update `content_item` rule in grammar

### Step 4: Update all golden tests
- [ ] Update mutation tests to use key:value syntax
- [ ] Update parse tests for new syntax
- [ ] Add tests for quoted localized dates
- [ ] Add round-trip tests

### Step 5: Test locale round-trips
- [ ] English: parse → mutate → write → parse
- [ ] Spanish: parse → mutate → write → parse
- [ ] German: parse → mutate → write → parse
- [ ] Chinese: parse → mutate → write → parse
- [ ] Russian: parse → mutate → write → parse
- [ ] Portuguese: parse → mutate → write → parse

---

## Test Cases

### Parse Tests

| Test | Input | Expected |
|------|-------|----------|
| Unquoted ISO | `planned:2024-03-15` | planned_date = "2024-03-15" |
| Quoted localized | `planned:"15 November 2024"` | planned_date = "15 November 2024" |
| Unquoted datetime | `done:2024-03-15T14:30` | done_date = "2024-03-15T14:30" |
| Quoted datetime | `done:"15 November 2024 14:30"` | done_date = "15 November 2024 14:30" |

### Mutation Tests (per locale)

| Locale | Expected Output |
|--------|-----------------|
| en | `planned:"15 November 2024"` |
| es | `planned:"15 noviembre 2024"` |
| de | `planned:"15. November 2024"` |
| zh | `planned:"2024年11月15日"` |
| ru | `planned:"15 ноября 2024"` |
| pt_BR | `planned:"15 de novembro de 2024"` |

---

## Migration / Breaking Changes

**This is a breaking change for files using positional dates:**

```markdown
# Before (no longer supported)
- [x] 2024-03-15 2024-03-20 Task

# After (new format)
- [x] Task planned:2024-03-15 done:2024-03-20
```

**Option for backward compatibility:**
- Keep parsing positional ISO dates (read-only)
- Always output key:value format (write)
- Allows gradual migration

---

## Questions

1. **Backward compat?** Keep parsing positional ISO dates or break completely?
2. **Quote style?** Double quotes only, or allow single quotes?
3. **Escape handling?** How to handle quotes inside quoted values? (Currently: `\"`)
