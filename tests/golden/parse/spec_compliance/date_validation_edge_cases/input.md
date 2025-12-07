# Spec Compliance: Date Validation Edge Cases

Per spec section 2.3 (lines 102-108), invalid dates should warn and be ignored.

## Invalid Dates (should warn and ignore)

- [ ] Month zero planned:2025-00-15
- [ ] Month 13 planned:2025-13-15
- [ ] Day zero planned:2025-06-00
- [ ] Day 32 planned:2025-06-32
- [ ] Feb 29 non-leap year planned:2025-02-29
- [ ] April 31st planned:2025-04-31
- [ ] November 31st planned:2025-11-31

## Valid Dates (should parse correctly)

- [ ] Leap year Feb 29 planned:2024-02-29
- [ ] January 31st planned:2025-01-31
- [ ] December 31st planned:2025-12-31
