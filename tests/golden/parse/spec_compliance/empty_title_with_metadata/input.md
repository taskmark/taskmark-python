# Spec Compliance: Empty Title with Metadata

Per spec section 2.2, description requires "1-unlimited chars".
Tasks with only metadata but no title text should warn.

- [ ] @alice
- [ ] #urgent
- [ ] +project
- [ ] due:2024-03-15
- [ ] @alice #tag +proj due:2024-03-15 ~2h
- [ ] (A)
- [ ] (A) @alice #tag
