# Parser Tests
# Consolidated tests for grammar.lark tokenization
# Each test exercises multiple features simultaneously

# All checkbox states with various list markers
---
- [ ] Open task
- [x] Done task
- [X] Done uppercase
- [.] Working on it
- [-] Never mind
- [!] Waiting on something
* [ ] Asterisk marker open
===
tasks:
  - state: open
    title: Open task
  - state: done
    title: Done task
  - state: done
    title: Done uppercase
  - state: in_progress
    title: Working on it
  - state: cancelled
    title: Never mind
  - state: blocked
    title: Waiting on something
  - state: open
    title: Asterisk marker open
---

# Priority formats: letter, numeric, word
---
- [ ] (A) Letter priority with [brackets] in title (see issue)
- [ ] (15) Numeric priority
- [ ] (urgent) Word priority
===
tasks:
  - state: open
    title: Letter priority with [brackets] in title (see issue)
    priority: A
  - state: open
    title: Numeric priority
    priority: "15"
  - state: open
    title: Word priority
    priority: urgent
---

# Full metadata: project, tags, assignees, estimate, dates, recurrence
---
- [ ] (A) Sprint planning +company/team/v2.1 @alice @bob @user-name #urgent #backend #q4 ~4h due:2024-03-20 planned:2024-03-15 repeat:weekly
===
state: open
title: Sprint planning
priority: A
project_path: company/team/v2.1
assignees: [alice, bob, user-name]
tags: [urgent, backend, q4]
estimate_minutes: 240
due_date: "2024-03-20"
planned_date: "2024-03-15"
recurrence: weekly
---

# All date fields with datetime and timezone variants
---
- [x] Completed task due:2024-03-20T09:00 planned:2024-03-15T14:00Z created:2024-01-01 started:2024-02-01 done:2024-03-01 paused:2024-02-15
- [ ] Task with timezone planned:2024-03-20T09:00+05:00
===
tasks:
  - state: done
    title: Completed task
    due_date: "2024-03-20T09:00"
    planned_date: "2024-03-15T14:00Z"
    created_date: "2024-01-01"
    started_date: "2024-02-01"
    done_date: "2024-03-01"
    paused_date: "2024-02-15"
  - state: open
    title: Task with timezone
    planned_date: "2024-03-20T09:00+05:00"
---

# Estimate formats: hours, minutes (min alias), days
---
- [ ] Two hours ~2h
- [ ] Ninety minutes ~90min
- [ ] Six days ~6d
===
tasks:
  - state: open
    title: Two hours
    estimate_minutes: 120
  - state: open
    title: Ninety minutes
    estimate_minutes: 90
  - state: open
    title: Six days
    estimate_minutes: 8640
---

# Recurrence patterns
---
- [ ] Daily standup repeat:daily @team #standup ~15min
- [ ] Weekly review repeat:weekly +project @alice ~2h
- [ ] Monthly report repeat:monthly #report due:2024-03-01
===
tasks:
  - state: open
    title: Daily standup
    recurrence: daily
    assignees: [team]
    tags: [standup]
    estimate_minutes: 15
  - state: open
    title: Weekly review
    recurrence: weekly
    project_path: project
    assignees: [alice]
    estimate_minutes: 120
  - state: open
    title: Monthly report
    recurrence: monthly
    tags: [report]
    due_date: "2024-03-01"
---

# Custom fields: simple, quoted, angle-bracket URL, greedy multi-word
---
- [ ] Bug fix type:bug ticket:ENG-123 severity:high desc:"fix the login bug" url:<https://example.com/path>
- [ ] Task with greedy values f1:val1 f2:multi word value until next f3:another value here
===
tasks:
  - state: open
    title: Bug fix
    custom_fields:
      type: bug
      ticket: ENG-123
      severity: high
      desc: fix the login bug
      url: https://example.com/path
  - state: open
    title: Task with greedy values
    custom_fields:
      f1: val1
      f2: multi word value until next
      f3: another value here
---

# Escaping: all escapable markers mixed with real metadata
---
- [ ] Email john\@example.com and literal \~home \#notag \+notproj \:colon @alice #urgent +project
===
state: open
title: "Email john @example.com and literal ~home #notag +notproj :colon"
assignees: [alice]
tags: [urgent]
project_path: project
---

# Multiple escapes without real metadata
---
- [ ] All escaped \@user \#tag \+proj \~est \:val
===
state: open
title: "All escaped @user #tag +proj ~est :val"
---

# Greedy key:value stops at markers
---
- [ ] Task @user note:long value stops here #tag more:text until end
===
state: open
title: Task
assignees: [user]
tags: [tag]
custom_fields:
  note: long value stops here
  more: text until end
---

# Indentation creates subtask hierarchy
---
- [ ] Parent task +project @alice
  - [x] Child task #done ~30min
    - [ ] Grandchild task due:2024-12-31
===
state: open
title: Parent task
project_path: project
assignees: [alice]
subtasks:
  - state: done
    title: Child task
    tags: [done]
    estimate_minutes: 30
    subtasks:
      - state: open
        title: Grandchild task
        due_date: "2024-12-31"
---

# Complex title with brackets, parens, and metadata after
---
- [ ] (B) Fix issue [JIRA-123] for release (v2.0) +backend/api @dev-team #critical ~8h due:2024-12-31
===
state: open
title: Fix issue [JIRA-123] for release (v2.0)
priority: B
project_path: backend/api
assignees: [dev-team]
tags: [critical]
estimate_minutes: 480
due_date: "2024-12-31"
---

# Estimate edge cases: minutes shorthand, single digit
---
- [ ] Quick task ~5m
- [ ] Half hour ~30m
- [ ] One minute ~1m
===
tasks:
  - state: open
    title: Quick task
    estimate_minutes: 5
  - state: open
    title: Half hour
    estimate_minutes: 30
  - state: open
    title: One minute
    estimate_minutes: 1
---

# Timezone edge cases: negative offset, zero offset
---
- [ ] West coast meeting due:2024-03-20T09:00-08:00
- [ ] UTC meeting planned:2024-03-20T14:00+00:00
===
tasks:
  - state: open
    title: West coast meeting
    due_date: "2024-03-20T09:00-08:00"
  - state: open
    title: UTC meeting
    planned_date: "2024-03-20T14:00+00:00"
---

# Quoted values with escaped quotes
---
- [ ] Task desc:"He said \"hello\" and left" note:"Another quoted value"
===
state: open
title: Task
custom_fields:
  desc: "He said \"hello\" and left"
  note: Another quoted value
---

# Backslash escape
---
- [ ] Path is C\:\\Users\\name
===
state: open
title: "Path is C :\\Users\\name"
---

# WORD_COLON - trailing colon without value becomes part of title
---
- [ ] Note: this has a trailing colon word
===
state: open
title: "Note: this has a trailing colon word"
---

# Metadata ordering variations - metadata can appear anywhere after checkbox
---
- [ ] @alice Task title here +project #tag
- [ ] #tag @bob Another task +proj
- [ ] +project First then title @user #label ~1h
===
tasks:
  - state: open
    title: Task title here
    assignees: [alice]
    project_path: project
    tags: [tag]
  - state: open
    title: Another task
    assignees: [bob]
    tags: [tag]
    project_path: proj
  - state: open
    title: First then title
    project_path: project
    assignees: [user]
    tags: [label]
    estimate_minutes: 60
---

# Notes (list items without checkbox) - parsed but not as tasks
---
- [ ] Task with notes below
  - This is a plain note
  - Another note here
===
state: open
title: Task with notes below
notes:
  - "This is a plain note"
  - "Another note here"
---

# Headings provide context (tested more in resolver, but parser must handle)
---
# Project Alpha +alpha @team-lead #q1

- [ ] Task under heading
===
state: open
title: Task under heading
project_path: alpha
assignees: [team-lead]
tags: [q1]
inherited_project_path: alpha
inherited_assignees: [team-lead]
inherited_tags: [q1]
---

# Multiple root tasks with mixed subtask depths
---
- [ ] First root +proj1
  - [ ] Sub 1.1
- [x] Second root +proj2 @alice
  - [.] Sub 2.1 in progress
  - [ ] Sub 2.2
    - [ ] Deep nested 2.2.1
- [ ] Third root standalone
===
tasks:
  - state: open
    title: First root
    project_path: proj1
    subtasks:
      - state: open
        title: Sub 1.1
  - state: done
    title: Second root
    project_path: proj2
    assignees: [alice]
    subtasks:
      - state: in_progress
        title: Sub 2.1 in progress
      - state: open
        title: Sub 2.2
        subtasks:
          - state: open
            title: Deep nested 2.2.1
  - state: open
    title: Third root standalone
---

# Edge case: metadata-only line (title becomes empty or minimal)
---
- [ ] +project @user #tag ~1h due:2024-01-01
===
state: open
title: ""
project_path: project
assignees: [user]
tags: [tag]
estimate_minutes: 60
due_date: "2024-01-01"
---
