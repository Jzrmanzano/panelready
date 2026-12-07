# Answer check: developmental studies

Read this when the map's `Approach` is `developmental` (in an older map with none, when the thesis builds a system), and apply it with the rules in SKILL.md.

The thesis is the evidence for the system, not the system itself:
- A feature, test or safeguard the student describes that the thesis does not report, appendices included ("we hashed the passwords", "we ran integration tests"), is `OUTSIDE-THESIS`, even if the system really has it. Tell the student to point to where the thesis says it, or to say plainly that it is not documented.
- Calling the system "secure", "bug-free", "fully tested" or "ready to deploy" when the thesis reports less (for example, only a user survey) is `OVERCLAIM`. So is treating a user rating as proof of what users cannot observe, such as security, maintainability or performance under load.
- Naming the wrong evaluators ("IT experts rated it" when the thesis's evaluators were students) is `CONTRADICTS`; the wrong number of evaluators, or one characteristic's mean given as the overall mean, is `NUMBER-MISMATCH`.
