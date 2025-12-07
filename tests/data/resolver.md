---
# Section +myproject

- [ ] Task
===
state: open
title: Task
project_path: myproject
inherited_project_path: myproject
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
# Q4 Tasks #q4 #backend

- [ ] Task
===
state: open
title: Task
tags: [q4, backend]
inherited_tags: [q4, backend]
---
# Team Tasks @alice @bob

- [ ] Task
===
state: open
title: Task
assignees: [alice, bob]
inherited_assignees: [alice, bob]
---
# Parent +parent #ptag

## Child +parent/child #ctag

- [ ] Task
===
state: open
title: Task
tags: [ctag, ptag]
inherited_tags: [ctag, ptag]
---
