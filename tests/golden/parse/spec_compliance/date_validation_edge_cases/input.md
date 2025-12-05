# Spec Compliance: Date Validation Edge Cases

Per spec section 2.3 (lines 102-108), invalid dates should warn and be ignored.

## Invalid Dates (should warn and ignore)

- [ ] 2025-00-15 Month zero
- [ ] 2025-13-15 Month 13
- [ ] 2025-06-00 Day zero
- [ ] 2025-06-32 Day 32
- [ ] 2025-02-29 Feb 29 non-leap year
- [ ] 2025-04-31 April 31st
- [ ] 2025-11-31 November 31st

## Valid Dates (should parse correctly)

- [ ] 2024-02-29 Leap year Feb 29
- [ ] 2025-01-31 January 31st
- [ ] 2025-12-31 December 31st
