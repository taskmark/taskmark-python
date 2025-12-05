# Spec Compliance: Invalid Date Warning

Per spec section 2.3 (lines 102-108), malformed dates should:
  - Warn at file:line
  - Ignore the field (treat as part of title)

- [ ] 2025-13-45 Invalid month and day
- [ ] 2025-02-30 February 30th doesn't exist
