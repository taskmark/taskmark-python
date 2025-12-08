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
    priority: 15
  - state: open
    title: Word priority
    priority: urgent
---
- [ ] (A) Sprint planning +company/team/v2.1 @alice @bob @user-name #urgent #backend #q4 ~4h due:2024-03-20 planned:2024-03-15 repeat:weekly
===
state: open
title: Sprint planning
priority: A
project_path: company/team/v2.1
assignees: [alice, bob, user-name]
tags: [backend, q4, urgent]
estimate_minutes: 240
due_date: "2024-03-20"
planned_date: "2024-03-15"
recurrence: weekly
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
- [ ] Email john\@example.com and literal \~home \#notag \+notproj \:colon @alice #urgent +project
===
state: open
title: "Email john@example.com and literal ~home #notag +notproj :colon"
assignees: [alice]
tags: [urgent]
project_path: project
---
- [ ] All escaped \@user \#tag \+proj \~est \:val
===
state: open
title: "All escaped @user #tag +proj ~est :val"
---
- [ ] Task @user note:long value stops here #tag more:text until end other:more text
===
state: open
title: Task
assignees: [user]
tags: [tag]
custom_fields:
  note: long value stops here
  more: text until end
  other: more text
---
- [ ] Parent task +project @alice
  - [x] Child task #done ~30min
  - [ ] Another child due:2024-12-31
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
  - state: open
    title: Another child
    due_date: "2024-12-31"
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
- [ ] Task desc:"He said \"hello\" and left" note:"Another quoted value"
===
state: open
title: Task
custom_fields:
  desc: "He said \"hello\" and left"
  note: Another quoted value
---
- [ ] Path is C\:\\Users\\name
===
state: open
title: "Path is C:\\Users\\name"
---
- [ ] Note: this has a trailing colon word
===
state: open
title: "Note: this has a trailing colon word"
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
- [ ] First root +proj1
  - [ ] Sub 1.1
- [x] Second root +proj2 @alice
  - [.] Sub 2.1 in progress
  - [ ] Sub 2.2
  - [ ] Sub 2.3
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
      - state: open
        title: Sub 2.3
  - state: open
    title: Third root standalone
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
- [ ] Unicode café résumé naïve 日本語 emoji 🎯📝✅
===
state: open
title: "Unicode café résumé naïve 日本語 emoji 🎯📝✅"
---
- [ ] Double backslash \\@NotUser \\#NotTag \\+NotProj stays escaped
===
state: open
title: "Double backslash \\@NotUser \\#NotTag \\+NotProj stays escaped"
---
- [ ] (Z) Low priority all metadata +deep/nested/proj/v3.2.1 @alice @bob @charlie #p1 #p2 #p3 ~12h due:2024-12-31T23:59:59 planned:2024-01-01T00:00:00Z created:2024-01-01 started:2024-06-15 repeat:2weeks ticket:PROJ-999 env:production note:"complex value"
===
state: open
title: Low priority all metadata
priority: Z
project_path: deep/nested/proj/v3.2.1
assignees: [alice, bob, charlie]
tags: [p1, p2, p3]
estimate_minutes: 720
due_date: "2024-12-31T23:59:59"
planned_date: "2024-01-01T00:00:00Z"
created_date: "2024-01-01"
started_date: "2024-06-15"
recurrence: 2weeks
custom_fields:
  ticket: PROJ-999
  env: production
  note: complex value
---
- [x] Parent with mixed state children +main @lead #release
  - [.] In progress child ~2h due:2024-03-15
  - [-] Cancelled subtask
  - [!] Blocked subtask waiting:external
  - [ ] Open subtask #todo
    - [ ] Deeply nested grandchild @dev
===
state: done
title: Parent with mixed state children
project_path: main
assignees: [lead, dev]
tags: [release, todo]
subtasks:
  - state: in_progress
    title: In progress child
    estimate_minutes: 120
    due_date: "2024-03-15"
  - state: cancelled
    title: Cancelled subtask
  - state: blocked
    title: Blocked subtask
    custom_fields:
      waiting: external
  - state: open
    title: Open subtask
    tags: [todo]
    subtasks:
      - state: open
        title: Deeply nested grandchild
        assignees: [dev]
---
- [ ] URL fields website:<https://example.com/path?q=1&b=2> repo:<https://github.com/org/repo> api:<http://localhost:8080/api/v1>
===
state: open
title: URL fields
custom_fields:
  website: https://example.com/path?q=1&b=2
  repo: https://github.com/org/repo
  api: http://localhost:8080/api/v1
---
- [ ] Greedy stops at markers field1:value one two @user field2:more stuff #tag field3:final value
===
state: open
title: Greedy stops at markers
assignees: [user]
tags: [tag]
custom_fields:
  field1: value one two
  field2: more stuff
  field3: final value
---
# Level 1 +proj1 @manager #q1

## Level 2 +sub @team

### Level 3 +deep #focused

- [ ] Task inherits all heading levels
===
state: open
title: Task inherits all heading levels
project_path: proj1/sub/deep
assignees: [team, manager]
tags: [focused, q1]
inherited_project_path: proj1/sub/deep
inherited_assignees: [team, manager]
inherited_tags: [focused, q1]
---
- [ ] Task with #repeat subtask and notes
  - [ ] Setup step #repeat
  - [ ] One-time step #onetime
  - Recurring note #repeat
  - Regular note
===
state: open
title: Task with subtask and notes
tags: [onetime, repeat]
subtasks:
  - state: open
    title: Setup step
    tags: [repeat]
  - state: open
    title: One-time step
    tags: [onetime]
notes:
  - text: Recurring note
    has_repeat_tag: true
  - text: Regular note
    has_repeat_tag: false
---
- [ ] Multiple projects merge +base +base/child +base/child/leaf @a @b #x #y
===
state: open
title: Multiple projects merge
project_path: base/child/leaf
assignees: [a, b]
tags: [x, y]
---
- [ ] Negative timezone due:2024-03-20T09:00-05:00 planned:2024-03-20T14:00-08:00
- [ ] Positive timezone due:2024-03-20T09:00+05:30 planned:2024-03-20T14:00+09:00
- [ ] Zulu time due:2024-03-20T09:00Z planned:2024-03-20T14:00Z
===
tasks:
  - state: open
    title: Negative timezone
    due_date: "2024-03-20T09:00-05:00"
    planned_date: "2024-03-20T14:00-08:00"
  - state: open
    title: Positive timezone
    due_date: "2024-03-20T09:00+05:30"
    planned_date: "2024-03-20T14:00+09:00"
  - state: open
    title: Zulu time
    due_date: "2024-03-20T09:00Z"
    planned_date: "2024-03-20T14:00Z"
---
- [ ] Quoted with escapes desc:"Path C:\\Users\\name" cmd:"echo \"hello\"" json:"{\"key\": \"val\"}"
===
state: open
title: Quoted with escapes
custom_fields:
  desc: "Path C:\\Users\\name"
  cmd: "echo \"hello\""
  json: "{\"key\": \"val\"}"
---
- [ ] Special markdown chars: **bold** _italic_ [link](url) `code` <html>
===
state: open
title: "Special markdown chars: **bold** _italic_ [link](url) `code` <html>"
---
- [ ] HTML entities &amp; &lt; &gt; &quot; &#39; in title
===
state: open
title: "HTML entities &amp; &lt; &gt; &quot; &#39; in title"
---
- [ ] (99) Max numeric priority ~999h
===
state: open
title: Max numeric priority
priority: 99
estimate_minutes: 59940
---
# Heading with custom key:value @inherit #htag

- [ ] Task gets heading context +local
===
state: open
title: Task gets heading context
project_path: local
assignees: [inherit]
tags: [htag]
inherited_assignees: [inherit]
inherited_tags: [htag]
---
- [ ] Email user\@domain.com CC other\@test.org mentions @real-user
===
state: open
title: "Email user@domain.com CC other@test.org mentions"
assignees: [real-user]
---
- [ ] Backticks `code` and ```blocks``` inline
===
state: open
title: "Backticks `code` and ```blocks``` inline"
---
- [ ] Special chars in title: <>&"' preserved
===
state: open
title: "Special chars in title: <>&\"' preserved"
---
- [ ] Has real +Project but \@escaped at sign mixed
===
state: open
title: "Has real but @escaped at sign mixed"
project_path: Project
---
- [ ] Date with text\:with\:colons and due:2024-03-15
===
state: open
title: "Date with text:with:colons and"
due_date: "2024-03-15"
---
- [ ] Word boundary test foo#notag bar@notuser baz+notproj
===
state: open
title: "Word boundary test foo#notag bar@notuser baz+notproj"
---
- [ ] Adjacent tokens @alice@bob #tag1#tag2 +proj1+proj2
===
# Adjacent tokens without whitespace: first is metadata, rest become title text
# @alice is assignee, @bob becomes WORD (no preceding space)
# #tag1 is tag, #tag2 becomes WORD
# +proj1 is project, +proj2 becomes WORD
state: open
title: "Adjacent tokens @bob #tag2 +proj2"
assignees: [alice]
tags: [tag1]
project_path: proj1
---
- [ ] Colon in URL style http\://example.com/path
===
state: open
title: "Colon in URL style http://example.com/path"
---
- [ ] Estimate edge cases ~0h ~0.5h ~.5h
===
state: open
title: "Estimate edge cases"
estimate_minutes: 30
---
- [ ] Priority after metadata @alice (A) task title
===
state: open
title: "Priority after metadata (A) task title"
assignees: [alice]
---
- [ ] Empty quoted value field:""
===
state: open
title: "Empty quoted value"
custom_fields:
  field: ""
---
- [ ] Unclosed quote field:"value without end
===
# Unclosed quotes become title text since grammar can't distinguish from properly quoted
# values without complex lookahead. Per spec this is a WARNING-level error.
state: open
title: 'Unclosed quote field: "value without end'
---
- [ ] Mixed case state markers test
- [X] Uppercase X done
- [x] Lowercase x done
===
tasks:
  - state: open
    title: Mixed case state markers test
  - state: done
    title: Uppercase X done
  - state: done
    title: Lowercase x done
---
- [ ] Whitespace in estimate ~2 h
===
state: open
title: "Whitespace in estimate ~2 h"
---
- [ ] Decimal estimate ~1.5h ~2.25d
===
state: open
title: "Decimal estimate"
estimate_minutes: 3240
---
- [ ] Date without value due: planned:2024-01-01
===
state: open
title: "Date without value due:"
planned_date: "2024-01-01"
---
- [ ] Consecutive escaped chars \@\#\+\~
===
state: open
title: "Consecutive escaped chars @#+~"
---
- [ ] Tab	in	title	here
===
state: open
title: "Tab in title here"
---
- [ ] Newline escape test key:"line1\nline2"
===
state: open
title: "Newline escape test"
custom_fields:
  key: "line1\\nline2"
---
- [ ] Priority with spaces ( A ) task
===
state: open
title: "Priority with spaces ( A ) task"
---
- [ ] +proj @user #tag ~1h due:2024-01-01
===
state: open
title: ""
project_path: proj
assignees: [user]
tags: [tag]
estimate_minutes: 60
due_date: "2024-01-01"
---
- [ ] Repeat patterns repeat:every-2-weeks repeat:weekdays
===
state: open
title: "Repeat patterns"
recurrence: weekdays
---
- [ ] Number at start of assignee @123user @user123
===
state: open
title: "Number at start of assignee"
assignees: [123user, user123]
---
- [ ] Hyphen edge cases @user-name-here +proj-name-here #tag-name-here
===
state: open
title: "Hyphen edge cases"
assignees: [user-name-here]
project_path: proj-name-here
tags: [tag-name-here]
---
- [ ] Underscore edge cases @user_name +proj_name #tag_name
===
state: open
title: "Underscore edge cases"
assignees: [user_name]
project_path: proj_name
tags: [tag_name]
---
- [ ] Dot in project +company.team.v1.2.3
===
state: open
title: "Dot in project"
project_path: company.team.v1.2.3
---
- [ ] Slash at end of project +project/
===
state: open
title: "Slash at end of project"
project_path: project/
---
- [ ] Double slash in project +a//b
===
state: open
title: "Double slash in project"
project_path: a//b
---
- [ ] Start with number project +1project
===
state: open
title: "Start with number project"
project_path: 1project
---
