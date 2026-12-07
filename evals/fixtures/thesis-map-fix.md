# Thesis Map

## Meta
- Title: EnrollEase: A Web-Based Enrollment System for Northfield State College
- Level: undergraduate capstone
- Discipline: Information Technology
- Approach: developmental
- Version: v1
- Source file: thesis.md

## Objectives
| ID | Objective or research question | Locator | Answered by | Where answered | Status |
|----|--------------------------------|---------|-------------|----------------|--------|
| O1 | Develop a web-based enrollment system (EnrollEase) | §1.2 | M1 | §3.1 (method only; no chapter describes the finished system, and §5.1 does not state it) | PARTIAL |
| O2 | Evaluate its usability with the System Usability Scale | §1.2 | C2, N6 | §4.3, Table 4.3 (the conclusion in §5.1 does not state it) | PARTIAL |
| O3 | Compare enrollment time with the manual process | §1.2 | C1, N3, N4 | §4.2, Table 4.2, §5.1 | ANSWERED |
| O4 | Assess the effect of EnrollEase on registrar staff workload | §1.2 | - | - | NOT ANSWERED |

## Fix before the defense
| ID | Problem | Evidence | Locator | Map IDs |
|----|---------|----------|---------|---------|
| F1 | The stated reduction in enrollment time does not match Table 4.2 | (47 - 18) / 47 = 61.7%, but §4.2 states a 72% reduction | §4.2, Table 4.2 | N3, N4, N8 |

## Related studies
| ID | Study | What it did or found | How this thesis differs, as stated | Locator |
|----|-------|----------------------|------------------------------------|---------|
| R1 | Reyes and Cruz (2021), online enrollment system, private university | Subjects chosen online; payment and the certificate of registration still at the registrar | EnrollEase finishes enrollment online, to the printed certificate | §2.1, §2.2 |
| R2 | Santos (2019), mobile pre-registration app, state university | Shortened registrar queues; enrollment still confirmed in person | EnrollEase finishes enrollment online, and compares enrollment time with the manual process | §2.1, §2.2 |
| R3 | Dela Pena et al. (2022), cloud-based student portal | Evaluated with ISO 25010; IT experts and students rated it highly acceptable; enrollment time not measured | EnrollEase compares enrollment time with the manual process | §2.1, §2.2 |

## Research gap and contribution
| ID | Statement as written | Kind | Locator |
|----|----------------------|------|---------|
| G1 | None of the reviewed systems lets a student finish enrollment, to the printed certificate, without going to the registrar | gap | §2.2 |
| G2 | None of the reviewed systems compared enrollment time with the manual process | gap | §2.2 |
| G3 | "EnrollEase is the first fully online enrollment system for a state college in the region" | contribution | §2.2 |

## Claims
| ID | Statement | Locator | Evidence offered | Wording strength |
|----|-----------|---------|------------------|------------------|
| C1 | EnrollEase reduced average enrollment time from 47 to 18 minutes | §4.2, Table 4.2 | Timed trial with 30 students | "reduced" |
| C2 | Respondents rated the usability of EnrollEase as excellent | §4.3, Table 4.3 | SUS survey, 118 respondents | "rated" |
| C3 | The results suggest EnrollEase can improve enrollment efficiency at the college | §5.1 | C1, C2 | "suggest" |

## Numbers
| ID | Value | Unit | Meaning | Locator |
|----|-------|------|---------|---------|
| N1 | 118 | respondents | Usability survey sample | §3.3, Table 4.1 |
| N2 | 168 | students | Survey population: second-year IT students | §3.3 |
| N3 | 47 | minutes | Average enrollment time, manual process | Table 4.2 |
| N4 | 18 | minutes | Average enrollment time with EnrollEase | Table 4.2 |
| N5 | 30 | students | Timed-trial participants | §3.4 |
| N6 | 84.1 | SUS score (0-100) | Mean usability score | Table 4.3 |
| N7 | 5 | % | Margin of error in Slovin's formula | §3.3 |
| N8 | 72 | % | Reduction in average enrollment time, as stated | §4.2 |

## Method decisions
| ID | Choice | Justification as stated | Locator |
|----|--------|-------------------------|---------|
| M1 | Agile Scrum development | "allowed iterative feedback from registrar staff" | §3.1 |
| M2 | Slovin's formula for the survey sample (N = 168, e = 5%) | "to obtain a representative sample of the population" | §3.3 |
| M3 | System Usability Scale questionnaire | "a widely used standard instrument for usability" | §3.5 |
| M4 | Convenience sampling for the timed trial | NO JUSTIFICATION IN TEXT | §3.4 |

## Limitations
| ID | Limitation | Locator |
|----|------------|---------|
| L1 | The timed trial used 30 students from the College of Engineering only | §1.6 |
| L2 | Online payment was tested in sandbox mode only, without real transactions | §1.6 |

## Scope exclusions
| ID | Excluded | Locator |
|----|----------|---------|
| S1 | Satellite campuses; the system covers the main campus only | §1.5 |
| S2 | Grade encoding and class scheduling | §1.5 |

## Terms
| ID | Term | Definition as stated | Locator |
|----|------|----------------------|---------|
| T1 | Enrollment time | From student login to printing the certificate of registration | §1.7 |

## Exposure list (ranked, highest risk first)
1. [O4] Objective 4 (registrar staff workload) is never answered: no result or conclusion addresses it.
2. [O1, O2] The conclusion does not state the answers to objectives 1 and 2.
3. [O1, M1] No unit, integration or user acceptance testing is reported; the only evaluation is the SUS survey.
4. [O1] No security or data privacy measures are described, though EnrollEase keeps student records.
5. [M4, N5, L1] Timed trial uses a convenience sample of 30 students from one college, with no justification for the sampling method.
6. [C1, L1] The time reduction comes from one college's students but is stated for the system in general.
7. [C3] Efficiency claim for the whole college rests on a single-college trial.
8. [G3, R1, R2, R3] The claim to be the first fully online enrollment system for a state college in the region rests on the three systems Chapter 2 reviewed.
9. [G1, L2] The gap is enrollment finished without the registrar, but online payment was tested in sandbox mode only.
10. [M2, N1, N2] Slovin's formula assumptions are not discussed, and the thesis does not say how the 118 respondents were picked.
11. [L2] Payment was never tested with real transactions.
12. [O1, M1] No deployment or upkeep plan: where EnrollEase will run, and who maintains it after turnover.

## Gaps (what a panel may expect but the text lacks)
- No unit, integration or user acceptance testing is reported; the only evaluation is the SUS survey.
- No security or data privacy measures are described, though the system keeps student records.
- No deployment or upkeep plan.
- How the 118 survey respondents were picked from the 168 students is not stated.

## Revisions
| Version | Date | Source file | Changed | New | Removed |
|---------|------|-------------|---------|-----|---------|
| v1 | 2026-11-27 | thesis.md | - | - | - |
