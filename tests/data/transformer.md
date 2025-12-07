# Transformer Tests
# Tests for _transformer.py: AST to ParsedTask, subtasks, notes

# Single subtask
---
- [ ] Parent
  - [ ] Child
===
state: open
title: Parent
subtasks:
  - state: open
    title: Child
---

# Multiple subtasks with different states
---
- [ ] Parent
  - [ ] First
  - [x] Second
  - [.] Third
===
state: open
title: Parent
subtasks:
  - state: open
    title: First
  - state: done
    title: Second
  - state: in_progress
    title: Third
---

# Nested subtasks (3 levels)
---
- [ ] Level 1
  - [ ] Level 2
    - [ ] Level 3
===
state: open
title: Level 1
subtasks:
  - state: open
    title: Level 2
    subtasks:
      - state: open
        title: Level 3
---

# Single note
---
- [ ] Task
  - This is a note
===
state: open
title: Task
notes:
  - "This is a note"
---

# Multiple notes
---
- [ ] Task
  - First note
  - Second note
===
state: open
title: Task
notes:
  - "First note"
  - "Second note"
---

# Mixed subtasks and notes
---
- [ ] Parent
  - [ ] Subtask
  - A note
===
state: open
title: Parent
subtasks:
  - state: open
    title: Subtask
notes:
  - "A note"
---

# Note with #repeat tag
---
- [ ] Recurring
  - Setup checklist #repeat
===
state: open
title: Recurring
notes:
  - text: Setup checklist
    has_repeat_tag: true
---

# Multiple root tasks with subtasks
---
- [ ] Task A
  - [ ] A1
  - [ ] A2
- [ ] Task B
  - [ ] B1
===
tasks:
  - state: open
    title: Task A
    subtasks:
      - state: open
        title: A1
      - state: open
        title: A2
  - state: open
    title: Task B
    subtasks:
      - state: open
        title: B1
