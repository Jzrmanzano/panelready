# PanelReady part: developmental studies, which build and evaluate a system

<!-- Generated from skills/*/parts/developmental.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/developmental.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: add it to the Project files only if the thesis builds a system (in Gemini, attach it in each chat).

---

## panelready-intake

Read this for a study that builds and evaluates a system (Approach `developmental`), and follow it along with SKILL.md.

In a developmental study, the panel asks how the system was built and shown to work as much as what the survey found. Map each of these as a method decision with its justification as stated, and their counts and scores as numbers:
- **Development model**: the SDLC model (e.g. Agile Scrum, Waterfall, RAD, prototyping, V-model) and why it was chosen.
- **Requirements**: where they came from (interviews, observation, documents, a survey, a study of the existing system) and from whom.
- **Testing**: each level the thesis reports (unit, integration, system, user acceptance), who tested, how many test cases, and how many passed.
- **Evaluation**: the instrument (e.g. an ISO 25010-based questionnaire, SUS, TAM), the characteristics or constructs rated, who rated them and how many of each (IT experts, end users, the client), the rating scale with its verbal interpretation, and each mean the thesis reports. A questionnaire built from ISO 25010 is researcher-made: see **Does each test fit the study** in SKILL.md for its validation and reliability.
- **Security and data privacy**: how the system protects what it stores (log-in, user roles, password hashing, encryption, backups), and any data privacy law it cites. This is the system's data; the research participants' privacy is under **Studies with human participants** in SKILL.md.
- **Deployment and upkeep**: where the system runs or will run, the hardware, software and cost it needs, who maintains it after the study, and any training or turnover to the client.

An objective to build the system or a feature is answered where the thesis presents it working (its description, screens, modules or test results), not by the development method: trace it there.

List what the thesis leaves out under `Gaps`, and add it to the Exposure list, tied to the map ID of the closest item (the development model, the evaluation, or the objective to build):
- `[high]`: no testing reported beyond the user evaluation; a system that stores personal, academic, health or financial records with no word on security or data privacy.
- `[med]`: no reason for the development model or no source for the requirements; a characteristic only developers can judge (maintainability, portability, compatibility) rated by end users alone; evaluators whose role or number is not stated; no deployment or upkeep plan.
- `[low]`: test cases with no counts; no hardware, software or cost requirements.

---

## panelready-spar

Read this when the map's `Approach` is `developmental` (in an older map with none, when the thesis builds a system).

The panel presses on how the system was built and shown to work, not only on the survey:
- **Methodologist**: why this development model and not another, where the requirements came from, which tests were run (unit, integration, user acceptance) and how many test cases passed, and the evaluation: why this instrument (ISO 25010, SUS, TAM), who rated the system, and whether end users can judge characteristics such as maintainability.
- **Practitioner**: how the system protects the records it keeps (security and data privacy), where it will be deployed, what it costs to run, and who maintains it after the team leaves.
- **Domain expert**: what the system does that the related systems in the map do not.

If the thesis is silent on one of these, the map lists it under `Gaps` and in the Exposure list: ground the question in the map ID that the Exposure item names.

---

## panelready-check

Read this when the map's `Approach` is `developmental` (in an older map with none, when the thesis builds a system), and apply it with the rules in SKILL.md.

The thesis is the evidence for the system, not the system itself:
- A feature, test or safeguard the student describes that the thesis does not report, appendices included ("we hashed the passwords", "we ran integration tests"), is `OUTSIDE-THESIS`, even if the system really has it. Tell the student to point to where the thesis says it, or to say plainly that it is not documented.
- Calling the system "secure", "bug-free", "fully tested" or "ready to deploy" when the thesis reports less (for example, only a user survey) is `OVERCLAIM`. So is treating a user rating as proof of what users cannot observe, such as security, maintainability or performance under load.
- Naming the wrong evaluators ("IT experts rated it" when the thesis's evaluators were students) is `CONTRADICTS`; the wrong number of evaluators, or one characteristic's mean given as the overall mean, is `NUMBER-MISMATCH`.
