# Parser Tests
# Tests for grammar.lark tokenization: states, markers, metadata tokens

# States
---
- [ ] Open task
===
state: open
title: Open task
---
- [x] Done task
===
state: done
title: Done task
---
- [X] Done uppercase
===
state: done
title: Done uppercase
---
- [.] Working on it
===
state: in_progress
title: Working on it
---
- [-] Never mind
===
state: cancelled
title: Never mind
---
- [!] Waiting on something
===
state: blocked
title: Waiting on something
---

# List markers
---
* [ ] Task with asterisk
===
state: open
title: Task with asterisk
---

# Titles with special characters
---
- [ ] Title with [brackets] for v2.0 (see issue)
===
state: open
title: Title with [brackets] for v2.0 (see issue)
---

# Priority formats
---
- [ ] (A) High priority
===
state: open
title: High priority
priority: A
---
- [ ] (15) Numeric priority
===
state: open
title: Numeric priority
priority: "15"
---
- [ ] (urgent) Word priority
===
state: open
title: Word priority
priority: urgent
---

# Projects
---
- [ ] Task +company/team/v2.1
===
state: open
title: Task
project_path: company/team/v2.1
---

# Tags
---
- [ ] Task #urgent #backend #q4
===
state: open
title: Task
tags: [urgent, backend, q4]
---

# Assignees
---
- [ ] Task @alice @bob @user-name
===
state: open
title: Task
assignees: [alice, bob, user-name]
---

# Estimates
---
- [ ] Task ~2h
===
state: open
title: Task
estimate_minutes: 120
---
- [ ] Task ~90min
===
state: open
title: Task
estimate_minutes: 90
---
- [ ] Task ~2d
===
state: open
title: Task
estimate_minutes: 2880
---

# Dates
---
- [ ] Task due:2024-03-20 planned:2024-03-15 created:2024-01-01
===
state: open
title: Task
due_date: "2024-03-20"
planned_date: "2024-03-15"
created_date: "2024-01-01"
---
- [ ] Task started:2024-02-01 done:2024-03-01 paused:2024-02-15
===
state: open
title: Task
started_date: "2024-02-01"
done_date: "2024-03-01"
paused_date: "2024-02-15"
---

# Datetime with timezone
---
- [ ] Task due:2024-03-20T09:00 planned:2024-03-20T14:00Z
===
state: open
title: Task
due_date: "2024-03-20T09:00"
planned_date: "2024-03-20T14:00Z"
---
- [ ] Task planned:2024-03-20T09:00+05:00
===
state: open
title: Task
planned_date: "2024-03-20T09:00+05:00"
---

# Recurrence
---
- [ ] Daily repeat:daily
===
state: open
title: Daily
recurrence: daily
---
- [ ] Weekly repeat:weekly
===
state: open
title: Weekly
recurrence: weekly
---
- [ ] Monthly repeat:monthly
===
state: open
title: Monthly
recurrence: monthly
---

# Custom fields
---
- [ ] Task type:bug ticket:ENG-123
===
state: open
title: Task
custom_fields:
  type: bug
  ticket: ENG-123
---
- [ ] Task desc:"fix the bug"
===
state: open
title: Task
custom_fields:
  desc: fix the bug
---
- [ ] Task url:<https://example.com/path>
===
state: open
title: Task
custom_fields:
  url: https://example.com/path
---

# Escaping
# Escaped markers become literal text in title (not parsed as metadata)
---
- [ ] Home is \~
===
state: open
title: Home is ~
---
- [ ] Not a \#tag
===
state: open
title: "Not a #tag"
---
- [ ] Not a \+project
===
state: open
title: "Not a +project"
---
- [ ] Literal \:colon
===
state: open
title: "Literal :colon"
---
- [ ] Multiple \@escapes \#here \+too
===
state: open
title: "Multiple @escapes #here +too"
---
- [ ] Mix @alice with escaped \@bob
===
state: open
title: "Mix with escaped @bob"
assignees: [alice]
---
- [ ] Mix #urgent with escaped \#notag
===
state: open
title: "Mix with escaped #notag"
tags: [urgent]
---
- [ ] Mix +project with escaped \+notproject
===
state: open
title: "Mix with escaped +notproject"
project_path: project
---

# Greedy key:value parsing
---
- [ ] Task @user field:value stops here
===
state: open
title: Task
assignees: [user]
custom_fields:
  field: value stops here
---
- [ ] Task #tag field:value with spaces until end
===
state: open
title: Task
tags: [tag]
custom_fields:
  field: value with spaces until end
---
- [ ] Task f1:val1 f2:multi word value f3:another multi value
===
state: open
title: Task
custom_fields:
  f1: val1
  f2: multi word value
  f3: another multi value
---
- [ ] Task note:this is a long note with many words
===
state: open
title: Task
custom_fields:
  note: this is a long note with many words
---

# Full task with all metadata
---
- [ ] (A) Important task +project @alice @bob #urgent #backend ~4h due:2024-03-20
===
state: open
title: Important task
priority: A
project_path: project
assignees: [alice, bob]
tags: [urgent, backend]
estimate_minutes: 240
due_date: "2024-03-20"
---

# Indentation (raw parsing, no hierarchy)
---
  - [ ] Indented subtask
===
state: open
title: Indented subtask
---
    - [ ] Deep indented subtask
===
state: open
title: Deep indented subtask
---
	- [ ] Tab indented subtask
===
state: open
title: Tab indented subtask
