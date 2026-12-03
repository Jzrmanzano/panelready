# Thesis Map

## Meta
- Title: EnrollEase: A Web-Based Enrollment System for Northfield State College
- Level: undergraduate capstone
- Discipline: Information Technology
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
3. [M4, N5, L1] Timed trial uses a convenience sample of 30 students from one college, with no justification for the sampling method.
4. [C1, L1] The time reduction comes from one college's students but is stated for the system in general.
5. [C3] Efficiency claim for the whole college rests on a single-college trial.
6. [M2, N1, N2] Slovin's formula assumptions are not discussed.
7. [L2] Payment was never tested with real transactions.

## Gaps (what a panel may expect but the text lacks)
- No security or load testing is reported.

## Revisions
| Version | Date | Source file | Changed | New | Removed |
|---------|------|-------------|---------|-----|---------|
| v1 | 2026-11-27 | thesis.md | - | - | - |
