# Spec v2.0.1 Alignment Plan

## Summary

Align the Python implementation with the TaskMark spec v2.0.1.

---

## Findings

### Frontmatter Format

The spec has **inconsistencies**:

| Source | Field Name | Namespace |
|--------|------------|-----------|
| Spec docs (frontmatter.md, specification.md) | `datetime_format` | Flat (no namespace) |
| Spec tests (T06, T08, T11) | `date_format` | `taskmark:` namespace |
| Spec test T14 | `datetime_format` | Flat (no namespace) |

**Example from T11_locales/input_en_us.md:**
```yaml
---
taskmark:
  locale: en_US
  timezone: America/New_York
  date_format: "%B %d, %Y[ %H:%M]"
---
```

**Example from T14_custom_date_format/input.md:**
```yaml
---
locale: en_GB
datetime_format: "%d/%m/%Y[ %H:%M]"
timezone: Europe/London
---
```

**Spec documentation says:**
- Field name: `datetime_format` (not `date_format`)
- No `taskmark:` namespace mentioned in spec docs

### Bracket Syntax for Optional Time

The spec uses `[ %H:%M]` bracket syntax for optional time portions:
- `%d/%m/%Y[ %H:%M]` outputs `15/03/2024` for date-only or `15/03/2024 09:00` with time

---

## Questions for Spec

1. Should field be `datetime_format` or `date_format`?
2. Should there be a `taskmark:` namespace or flat format?
3. If both, which takes precedence?

---

## Proposed Changes

### Option A: Match Spec Tests (Current Behavior)

Support both `date_format` and `datetime_format` as aliases.
Support both flat format and `taskmark:` namespace.

```python
# In _extract_frontmatter():
if "taskmark" in data and isinstance(data["taskmark"], dict):
    tm = data["taskmark"]
    datetime_format = tm.get("datetime_format") or tm.get("date_format")
    # ...
else:
    datetime_format = data.get("datetime_format") or data.get("date_format")
    # ...
```

### Option B: Match Spec Docs (Strict)

Only support `datetime_format` and flat format per the spec documentation.

---

## Implementation Tasks

### 1. Frontmatter Parsing (`_parser.py`)

- [ ] Support `taskmark:` namespace (spec tests use this)
- [ ] Support both `date_format` and `datetime_format` field names
- [ ] Merge into single `datetime_format` field internally

### 2. Date Formatting (`_dates.py`)

- [ ] Rename internal field from `date_format` to `datetime_format`
- [ ] Implement bracket syntax `[ %H:%M]` for optional time portions
- [ ] Update `format_date()` to use `datetime_format`

### 3. Types (`_types.py`)

- [ ] Remove `date_format` field from `Frontmatter` dataclass
- [ ] Keep only `datetime_format`

### 4. Golden Tests

**Option A: Symlink spec tests**
```bash
ln -s ../spec/tests tests/spec_golden
```
- Pros: Always in sync with spec
- Cons: Different test structure, need adapter

**Option B: Copy and adapt spec tests**
- Pros: Full control
- Cons: May drift from spec

**Option C: Run both our tests and spec tests**
- Pros: Comprehensive coverage
- Cons: More maintenance

### 5. Test Runner Updates

**Structure comparison:**

| Aspect | Ours | Spec |
|--------|------|------|
| Input file | `input.md` | `input.md` |
| Linked files | `linked_*.md` | `input_*.md` → stripped to `*.md` |
| Parse expected | `expected.yaml` | `parsed.yaml` |
| Mutate expected | `expected.md` | `mutated.md` |
| Linked expected | `expected_*.md` | `mutated_*.md` |
| File links | `[text](linked_foo.md)` | `[[foo.md]]` (wiki-style) |

**Key Differences:**

1. **File link syntax**: Spec uses wiki-style `[[file.md]]`, we use markdown `[text](file.md)`
2. **Linked file naming**: Spec uses `input_*.md` prefix, we use `linked_*.md` prefix
3. **Parse result file**: Spec uses `parsed.yaml`, we use `expected.yaml`

**Example spec multi-file (T08):**
```
T08_multi_file/
  input.md              # Has [[backend.md]] and [[frontend.md]]
  input_backend.md      # Copied to backend.md in temp dir
  input_frontend.md     # Copied to frontend.md in temp dir
  parsed.yaml           # Expected parse output
  mutation.yaml         # Mutations to apply
  mutated.md            # Expected output
  mutated_backend.md    # Expected linked file output
  mutated_frontend.md   # Expected linked file output
```

**Changes needed to test runner:**

1. Add support for spec test directories (T01_*, T02_*, etc.)
2. Support both `parsed.yaml` and `expected.yaml`
3. Support both `mutated.md` and `expected.md`
4. Support both `input_*` and `linked_*` prefixes
5. Support both `mutated_*` and `expected_*` prefixes

### 6. Wiki-Style File Links (`_loader.py`)

**Current:** `[text](file.md)` - Markdown-style
**Spec:** `[[file.md]]` - Wiki-style

Need to support BOTH for spec compatibility.

```python
# Current pattern (Markdown)
_LINK_PATTERN = re.compile(r"^\s*\[([^\]]+)\]\(([^)]+\.md)\)\s*$")

# Add wiki pattern
_WIKI_LINK_PATTERN = re.compile(r"^\s*\[\[([^]]+\.md)\]\]\s*$")
```

---

### 7. Missing `in_progress` State (`_types.py`)

**CRITICAL**: We're missing the `[.]` in_progress state!

Spec has 5 states: `open`, `in_progress`, `done`, `cancelled`, `blocked`
We have 4 states: `open`, `done`, `cancelled`, `blocked`

**Changes needed:**

```python
# _types.py
class TaskState(StrEnum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"  # ADD THIS
    DONE = "done"
    CANCELLED = "cancelled"
    BLOCKED = "blocked"

CHECKBOX_TO_STATE: dict[str, TaskState] = {
    "[ ]": TaskState.OPEN,
    "[.]": TaskState.IN_PROGRESS,  # ADD THIS
    "[x]": TaskState.DONE,
    "[X]": TaskState.DONE,
    "[-]": TaskState.CANCELLED,
    "[!]": TaskState.BLOCKED,
}

STATE_TO_CHECKBOX: dict[str, str] = {
    "open": "[ ]",
    "in_progress": "[.]",  # ADD THIS
    "done": "[x]",
    "cancelled": "[-]",
    "blocked": "[!]",
}
```

Also need to update:
- `grammar.lark` to recognize `[.]`
- `_mutator.py` state machine transitions for `in_progress`

**State machine additions:**
```python
def _enter_in_progress(task: Task, today: str) -> None:
    """Action when entering 'in_progress' state. Sets started_date."""
    if task.started_date is None:
        task.started_date = today

def _exit_in_progress(task: Task, today: str) -> None:
    """Action when leaving 'in_progress' state. Clears started_date."""
    task.started_date = None

# Add to DEFAULT_STATE_MACHINE:
StateTransition("*", "in_progress", on_enter=_enter_in_progress),
StateTransition("in_progress", "open", on_exit=_exit_in_progress),
```

---

## Priority Order

1. **Add `in_progress` state** (fundamental spec compliance)
2. **Test runner updates** (to run spec tests)
3. **Wiki-style file links** (needed for spec tests)
4. **Frontmatter namespace** (needed for spec tests)
5. **Bracket syntax** (needed for spec tests with `[ %H:%M]`)

---

## Bracket Syntax Implementation

For `%d/%m/%Y[ %H:%M]`:

1. If date has time component → include bracketed portion: `15/03/2024 09:00`
2. If date-only → exclude bracketed portion: `15/03/2024`

```python
def apply_bracket_syntax(format_str: str, has_time: bool) -> str:
    """Remove bracketed portions if date-only."""
    if has_time:
        # Remove brackets, keep content
        return re.sub(r'\[([^\]]+)\]', r'\1', format_str)
    else:
        # Remove brackets and content
        return re.sub(r'\[[^\]]+\]', '', format_str)
```

---

## Decisions Made

1. **Which frontmatter format to support?**
   - [x] A: Both (flexible) - Support `taskmark:` namespace AND flat format

2. **Field name preference?**
   - [x] Both as aliases - Accept `date_format` and `datetime_format`

3. **How to handle spec tests?**
   - [ ] TBD - Need to decide on test integration approach

---

## Summary of All Changes Needed

### Critical (Spec Compliance) ✅ DONE
- [x] Add `in_progress` state (`[.]`) - _types.py, grammar.lark, _mutator.py
- [x] Add wiki-style file links `[[file.md]]` - _loader.py
- [x] Add `taskmark:` namespace support - _parser.py
- [x] Implement bracket syntax `[ %H:%M]` - _dates.py
- [x] Rename `date_format` to `datetime_format` internally - _types.py, _dates.py
- [x] Fix date field ordering (spec order: created, planned, started, paused, due, done)

### Test Runner ✅ DONE
- [x] Create new test runner for spec test structure (`tests/spec/test_spec_golden.py`)
- [x] Support `parsed.yaml` format
- [x] Support `mutated.md` format
- [x] Support `input_*` → `*.md` file prefix transformation
- [x] Support `mutated_*` expected file prefix
- [x] Support both single mutation and batch mutations format
- [ ] Delete our existing golden tests (pending)

### Still Needed ❌
- [ ] Add notes support - spec has `notes` array with `text`, `file`, `line`, `has_repeat_tag` (T05)
- [ ] Add escape sequence support - `\@`, `\+`, `\#`, `\~`, `\:`, `\\` (T09)
- [ ] Downstream metadata aggregation (subtask metadata bubbles to parent) (T05)
- [ ] Localized date parsing (parse `March 15, 2024` back to `2024-03-15`) (T11, T14)

---

## Feature Gap Analysis

Based on the spec tests (T01-T15), here's what we have vs need:

### We Have ✅
- Basic task parsing with 4 states (open, done, cancelled, blocked)
- Priority parsing `(A)`, `(1)`
- Project `+Name` and hierarchy `+A/B`
- Assignees `@name` (multiple)
- Tags `#name` (multiple)
- Estimates `~Nh`, `~Nm`, `~Nd`
- All date fields: created, planned, started, paused, due, done
- Custom fields `key:value`, `key:"quoted"`
- Section inheritance for projects, tags, assignees, custom fields
- Subtasks (nested)
- Recurrence with `repeat:daily`, `repeat:weekly`, `repeat:monthly`, `repeat:yearly`
- Explicit vs inherited tracking
- Multi-file with markdown-style links `[text](file.md)`
- Frontmatter with timezone and locale

### We Need ❌
- `[.]` in_progress state (T02)
- Notes (non-checkbox list items) with `#repeat` tracking (T05)
- Wiki-style file links `[[file.md]]` (T08)
- Escape sequences `\@`, `\+`, `\#`, `\~`, `\:`, `\\` (T09)
- `taskmark:` namespace in frontmatter (T06, T08, T11)
- Bracket syntax `[ %H:%M]` for optional time in format (T06, T11, T14)
- Downstream metadata aggregation (subtask metadata bubbles to parent) (T05)

### Not Sure 🤔
- `#repeat` tag special handling (not propagated to parent)
- Malformed line detection and preservation (T10)
- Warning/error codes (W001, E001, etc.)
- `file_links` array in parse output

---

## Spec Tests Overview (15 tests)

| Test | Features | Status |
|------|----------|--------|
| T01_minimal | Basic parsing + mutation | Likely passes |
| T02_all_states | 5 states + transitions | Need `in_progress` |
| T03_metadata_full | All metadata types | Likely passes |
| T04_inheritance | Section hierarchy | Likely passes |
| T05_subtasks_notes | Subtasks + notes | Need notes support |
| T06_frontmatter | Multi-file + locales | Need `taskmark:`, bracket syntax |
| T07_recurrence | Recurring tasks | Should work |
| T08_multi_file | File links + inheritance | Need wiki-style links |
| T09_escaping | Escape sequences | Need escape support |
| T10_edge_cases | Parser resilience | Need malformed handling |
| T11_locales | 8 language formats | Need bracket syntax |
| T12_team_standup | Real-world example | Depends on T02 |
| T13_sprint_planning | Sprint planning | Should work |
| T14_custom_date_format | UK locale | Need bracket syntax |
| T15_comprehensive | Full coverage | Depends on all above |
