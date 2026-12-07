# Intake: developmental studies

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
