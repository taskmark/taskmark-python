# Resolver Tests
# Tests for _resolver.py: inheritance from headings

# Project inheritance from heading
---
# Section +myproject

- [ ] Task
===
state: open
title: Task
project_path: myproject
inherited_project_path: myproject
---

# Project inheritance with explicit override
---
# Section +inherited

- [ ] Task +explicit
===
state: open
title: Task
project_path: inherited/explicit
inherited_project_path: inherited
explicit_project_path: explicit
---

# Tag inheritance from heading
---
# Q4 Tasks #q4 #backend

- [ ] Task
===
state: open
title: Task
tags: [q4, backend]
inherited_tags: [q4, backend]
---

# Assignee inheritance from heading
---
# Team Tasks @alice @bob

- [ ] Task
===
state: open
title: Task
assignees: [alice, bob]
inherited_assignees: [alice, bob]
---

# Nested heading inheritance
---
# Parent +parent #ptag

## Child +parent/child #ctag

- [ ] Task
===
state: open
title: Task
tags: [ctag, ptag]
inherited_tags: [ctag, ptag]
