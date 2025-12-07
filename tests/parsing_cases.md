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
* [ ] Task with asterisk
===
state: open
title: Task with asterisk
---
- [ ] Title with [brackets] for v2.0 (see issue)
===
state: open
title: Title with [brackets] for v2.0 (see issue)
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
- [ ] Task +company/team/v2.1
===
state: open
title: Task
project_path: company/team/v2.1
---
- [ ] Task #urgent #backend #q4
===
state: open
title: Task
tags: [urgent, backend, q4]
---
- [ ] Task @alice @bob @user-name
===
state: open
title: Task
assignees: [alice, bob, user-name]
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
- [ ] Task type:bug ticket:ENG-123 link:https://example.com
===
state: open
title: Task
custom_fields:
  type: bug
  ticket: ENG-123
  link: https://example.com
---
- [ ] Task desc:"fix the bug" url:<https://example.com/path>
===
state: open
title: Task
custom_fields:
  desc: fix the bug
  url: https://example.com/path
---
- [ ] Home is \~
===
state: open
title: Home is ~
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
