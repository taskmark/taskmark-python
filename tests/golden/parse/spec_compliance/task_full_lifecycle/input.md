# Spec Compliance: Full Lifecycle Task

Per spec section 2.2 and examples, tasks support multiple date fields
for tracking the full lifecycle of a task.

## Tasks with all date fields
- [ ] (A) Implement OAuth2 @alice +Auth ~8h planned:2024-03-10T09:00 due:2024-03-15T18:00 created:2024-03-01T10:00 started:2024-03-10T09:00 type:feature ticket:ENG-4739

## Blocked task with paused date
- [!] (B) Waiting for API access @bob +Backend planned:2024-03-11T09:00 due:2024-03-20 created:2024-03-05 started:2024-03-11 paused:2024-03-12T10:00

## Completed task with done date
- [x] (C) Write migration script @alice +Database ~3h planned:2024-03-09 done:2024-03-10T17:00 created:2024-03-08
