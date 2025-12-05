# TODO

Future enhancements and spec clarifications for taskmark-python.

## Future Enhancements +taskmark-python

### Natural Language Date Parsing

The spec (Section 11.1) mentions dateparser integration for natural language dates like `due:"next friday"`. Currently these are stored as-is without parsing.

- [ ] Integrate `dateparser` or `parsedatetime` library #enhancement
- [ ] Parse natural language dates in `due:`, `planned:`, etc. #enhancement
- [ ] Respect frontmatter `locale` setting #enhancement

### Frontmatter Timezone/Locale Application

The spec (Section 1.1) states that `locale` and `timezone` from frontmatter should be applied to date/time parsing. Currently these values are parsed and stored but not used.

- [ ] Apply `timezone` to datetime parsing #enhancement
- [ ] Apply `locale` to natural language date parsing #enhancement
- [ ] Store parsed datetimes with timezone info #enhancement

## Spec Clarifications Needed +taskmark-spec

These items work in the implementation but aren't documented in the spec. Consider updating the spec to document these behaviors.

- [ ] Document `@user` assignees in headers #documentation
- [ ] Document `recur:` alias for `repeat:` #documentation
- [ ] Document `.` support in project names (e.g., `+app/v1.2.3`) #documentation
- [ ] Document provenance fields (`explicit_*`, `inherited_*`) #documentation
