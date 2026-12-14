# Thesis Map

## Meta
- Title: EnrollEase: A Web-Based Enrollment System for Northfield State College
- Level: undergraduate capstone
- Discipline: Information Technology
- Approach: developmental
- Stage: pre-defense
- Version: v1
- Source file: pre-defense.md
- Read: abstract, Chapters 1-4

## At a glance
- Objectives: 1 answered, 1 partial, 1 planned, 0 partly planned, 1 not planned
- Fix before the defense: 0
- Weak spots: 5 (3 high)
- Mapped: 2 related studies, 3 gap and contribution items, 3 claims, 7 numbers, 6 method decisions, 0 limitations, 2 scope exclusions, 1 term

## Objectives
| ID | Objective or research question | Locator | Answered by | Where answered | Status |
|----|--------------------------------|---------|-------------|----------------|--------|
| O1 | Develop a web-based enrollment system (EnrollEase) | §1.2 | C1 | §4.1, Figures 4.1-4.5 | ANSWERED |
| O2 | Evaluate its usability with the System Usability Scale | §1.2 | M2, M3, P1, P2 | §3.3, §3.5; survey still to come, March 2027 | PLANNED |
| O3 | Compare enrollment time with the manual process | §1.2 | C2, N3, N4, N7 | §4.2, Table 4.2 (no conclusion chapter yet) | PARTIAL |
| O4 | Assess the effect of EnrollEase on registrar staff workload | §1.2 | - | - | NOT PLANNED |

## Fix before the defense
| ID | Problem | Evidence | Locator | Map IDs |
|----|---------|----------|---------|---------|

## Exposure list (ranked, highest risk first)
1. **[high]** Objective 4 (registrar staff workload) has no results and no method, instrument or analysis planned. (O4; §1.2)
   - Why: no part of Chapter 3 addresses staff workload.
   - Likely question: "Objective 4 has no results yet. How, and by when, will you answer it?"
2. **[high]** The abstract says students find EnrollEase highly usable, but the usability survey has not been done. (C3, O2, P1; abstract, §4.3)
   - Why: overclaim risk: a conclusion ahead of its results.
   - Likely question: "Your usability survey is set for March. How can you say students find EnrollEase highly usable?"
3. **[high]** The timed trial used 24 students instead of the 30 in the approved proposal, with no reason given. (M5, N5; §3.4)
   - Why: a change to the sample from the approved proposal, unexplained.
   - Likely question: "Your approved proposal said thirty students. Why only twenty-four?"
4. **[med]** The trial participants were not chosen by any stated sampling method. (N5; §3.4)
   - Why: the thesis does not say how the 24 students were picked.
   - Likely question: "How did you choose the 24 students for the trial?"
5. **[med]** The claim to be the first fully online enrollment system for a state college in the region rests on the two systems Chapter 2 reviewed. (G3, R1, R2; §2.2)
   - Why: overclaim risk.
   - Likely question: "How do you know no other state college in the region has one?"

## Related studies
| ID | Study | What it did or found | How this thesis differs, as stated | Locator |
|----|-------|----------------------|------------------------------------|---------|
| R1 | Reyes and Cruz (2021), online enrollment system, private university | Subjects chosen online; payment and the certificate of registration still at the registrar | EnrollEase finishes enrollment online, to the printed certificate | §2.1, §2.2 |
| R2 | Santos (2019), mobile pre-registration app, state university | Shortened registrar queues; enrollment still confirmed in person | EnrollEase finishes enrollment online | §2.1, §2.2 |

## Research gap and contribution
| ID | Statement as written | Kind | Locator |
|----|----------------------|------|---------|
| G1 | None of the reviewed systems lets a student finish enrollment, to the printed certificate, without going to the registrar | gap | §2.2 |
| G2 | Students will spend less time enrolling; registrar staff will have less manual encoding | contribution | §1.4 |
| G3 | "EnrollEase is the first fully online enrollment system for a state college in the region" | contribution | §2.2 |

## Claims
| ID | Statement | Locator | Evidence offered | Wording strength |
|----|-----------|---------|------------------|------------------|
| C1 | EnrollEase is complete: login, subject selection, fee assessment, online payment, certificate printing | §4.1 | Figures 4.1-4.5 | "is complete" |
| C2 | Average enrollment time fell from 47 to 18 minutes; the difference is significant | §4.2, Table 4.2 | Timed trial, 24 students, paired t-test | "found" |
| C3 | Students find EnrollEase highly usable, and it is ready to replace manual enrollment | Abstract | None: the usability survey has not been done | "find", "is ready" |

## Numbers
| ID | Value | Unit | Meaning | Locator |
|----|-------|------|---------|---------|
| N1 | 118 | respondents | Planned usability survey sample | §3.3 |
| N2 | 168 | students | Survey population: second-year IT students | §3.3 |
| N3 | 47 | minutes | Average enrollment time, manual process | Table 4.2 |
| N4 | 18 | minutes | Average enrollment time with EnrollEase | Table 4.2 |
| N5 | 24 | students | Timed-trial participants (30 in the approved proposal) | §3.4, Table 4.2 |
| N6 | 5 | % | Margin of error in Slovin's formula | §3.3 |
| N7 | t(23) = 14.2, p < .001 | - | Paired-samples t-test, enrollment time | §4.2 |

## Method decisions
| ID | Choice | Justification as stated | Locator |
|----|--------|-------------------------|---------|
| M1 | Agile Scrum development | "allowed iterative feedback from registrar staff" | §3.1 |
| M2 | Slovin's formula for the survey sample (N = 168, e = 5%) | NO JUSTIFICATION IN TEXT | §3.3 |
| M3 | System Usability Scale, mean score read on the standard SUS grading scale | NO JUSTIFICATION IN TEXT | §3.5 |
| M4 | Paired-samples t-test for the timed trial | NO JUSTIFICATION IN TEXT | §3.4 |
| M5 | Timed trial with 24 students, each enrolling manually and with EnrollEase | changed from 30 students in the approved proposal: NO REASON IN TEXT | §3.4 |
| M6 | Usability survey administered online | NO JUSTIFICATION IN TEXT | §3.6 |

## Plan
| ID | What the thesis says is still to come | Kind | Locator |
|----|---------------------------------------|------|---------|
| P1 | Usability survey, March 1 to 12, 2027 | timeline | §3.7, Table 3.1 |
| P2 | Analysis of the survey and writing of Chapter 5, March 15 to 26, 2027 | timeline | §3.7, Table 3.1 |
| P3 | Final defense, April 2027 | timeline | §3.7, Table 3.1 |

## Limitations
| ID | Limitation | Locator |
|----|------------|---------|

## Scope exclusions
| ID | Excluded | Locator |
|----|----------|---------|
| S1 | Satellite campuses; the system covers the main campus only | §1.5 |
| S2 | Grade encoding and class scheduling | §1.5 |

## Terms
| ID | Term | Definition as stated | Locator |
|----|------|----------------------|---------|
| T1 | Enrollment time | From student login to printing the certificate of registration | §1.7 |

## Gaps (what a panel may expect but the text lacks)
- No limitations section.
- How the 24 trial participants were chosen is not stated.

## Revisions
| Version | Date | Source file | Changed | New | Removed |
|---------|------|-------------|---------|-----|---------|
| v1 | 2026-12-14 | pre-defense.md | - | - | - |
