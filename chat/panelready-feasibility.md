# PanelReady part: feasibility studies (market, technical, management and financial studies of a business or project)

<!-- Generated from skills/*/parts/feasibility.md by `npx panelready chat`. Do not edit by hand. -->

Read this only when a PanelReady skill says to read `parts/feasibility.md`, and then only that skill's section.
In it, `SKILL.md` means that skill's instructions: its section of `panelready.md`, or the skill's own file, such as `panelready-intake.md`.
`scripts/<name>.py` means the attached `<name>.py`: run it if you have a Python tool; otherwise do what the step says to do without it.
For the user: add it to the Project files only if the thesis is a feasibility study (in Gemini, attach it in each chat).

---

## panelready-intake

Read this for a study that assesses whether a proposed business, product or project is viable (Approach `feasibility`), usually through a market, technical, management, financial and socio-economic study. Follow it along with SKILL.md.

The panel asks whether the figures behind "feasible" can be defended. Map each of these as a method decision with its justification as stated, and its figures as numbers:
- **Market study**: the target market and how demand was measured (a survey and its sample, secondary data, or both); the projected demand and supply, and how they were projected (the growth rate and the years); the unmet demand (demand minus supply); the market share the business assumes and why; the selling price and how it was set; the competitors named.
- **Technical study**: the product or service, the location and why it was chosen, the capacity, the process, and the main equipment and its cost.
- **Management study**: the form of ownership, the organization and staff, and the registrations, permits and licenses it needs before opening.
- **Financial study**: the total project cost and where the capital comes from (owners' equity, loans and their interest); the projection period; every stated assumption (sales growth, price and cost increases, depreciation method, taxes); the projected income statement and cash flows; the discount rate and why it was chosen; and the results: NPV, IRR, payback period, ROI, break-even point, and any sensitivity analysis.
- **Socio-economic study**: the jobs, taxes and community or environmental effects it claims, with any figures.

An objective about one aspect ("to determine the financial feasibility") is answered by that study's results and its stated conclusion: trace it there, not to the method. An overall conclusion of "feasible" rests on every study.

**Fix before the defense.** Recompute the financial measures with the script bundled in this skill's folder. Give each line the net cash flows the thesis used, year 0 first with the investment as a negative number, the discount rate, and the measures it reports; for ROI and the break-even point, give their inputs instead:
```
python3 <this skill's folder>/scripts/stats.py "Table 6.9: flows = -1,500,000; 420,000; 480,000; 520,000; 560,000; 600,000; rate = 12%; NPV = 324,125; IRR = 19.9%; payback = 3.1 years"
python3 <this skill's folder>/scripts/stats.py "Table 6.12: ROI = 16.7%, net income = 250,000, investment = 1,500,000" "Table 6.13: BEP = 10,000 units, fixed costs = 600,000, price = 150, variable cost = 90"
```
Flag `DECISION FLIPS`, `INCONSISTENT` and `IMPOSSIBLE` results, with the recomputed value in **Evidence** (the detail may name the slip, such as an NPV whose year 0 was also discounted). An `INCONSISTENT` NPV that the thesis's own discount factor table explains (factors rounded to two decimals, say) is not an error. Also check, by hand:
- The cash flows in the NPV table are the net cash flows of the projected cash flow statement, and the projected statements' totals add up.
- The unmet demand is the projected demand minus the projected supply, and the projected sales stay within the share of it the study assumes.
- An overall conclusion of "feasible" while a result says otherwise (an NPV below 0, an IRR below the discount rate, a payback beyond the projection period) is a **Contradictions** item.

Without Python, recompute the NPV and the payback period by hand, and say so.

List what the thesis leaves out under `Gaps`, and add it to the Exposure list, tied to the map ID of the closest item (the projection, the measure, or the objective):
- `[high]`: a market share, demand projection or sales forecast with no stated basis; an NPV or IRR with no discount rate, or none justified; projections with no stated assumptions.
- `[med]`: demand measured only by stated willingness to buy (an intention, not a purchase); a price not compared with competitors' prices; a location chosen with no stated criteria; permits or licenses not listed; loan interest or taxes left out of the projections; no sensitivity analysis (what happens if sales fall 20%).
- `[low]`: socio-economic benefits with no figures; staffing with no salary costs.

---

## panelready-spar

Read this when the map's `Approach` is `feasibility` (in an older map with none, when the thesis assesses whether a business or project is viable).

The panel presses on whether the figures behind "feasible" hold up:
- **Methodologist**: how demand was measured and projected (which survey and sample, which growth rate, over how many years), why that market share, and whether saying you would buy is the same as buying.
- **Domain expert** (business and finance): why that discount rate, what the NPV, IRR and payback period tell an investor, how depreciation, taxes and loan interest enter the projections, and what happens to the results if sales fall 20% or costs rise 10%. Ask that last question even if the thesis has no sensitivity analysis, grounded in its NPV and its sales projection.
- **Practitioner**: the location, the competitors and their prices, the permits needed before opening, the suppliers, and "would you put your own money into this?".
- **Chair**: whether each study (market, technical, management, financial, socio-economic) reaches its own conclusion, and whether the overall conclusion follows from all of them.

If the thesis is silent on one of these, the map lists it under `Gaps` and in the Exposure list: ground the question in the map ID that the Exposure item names.

---

## panelready-check

Read this when the map's `Approach` is `feasibility` (in an older map with none, when the thesis assesses whether a business or project is viable), and apply it with the rules in SKILL.md.

The financial figures are projections under the thesis's assumptions, not results:
- Presenting a projection as certain ("we will earn 2 million", "the business cannot fail", "there is no risk") is `OVERCLAIM`. Projected income, NPV and payback hold only under the stated assumptions, and a strong answer says so.
- Giving one measure the meaning of another (the NPV as the total profit, the IRR as the ROI, the payback period as the break-even point) is `CONTRADICTS`: cite the map item and what it measures.
- Defending a figure with a basis the thesis does not state (a discount rate "because it is the bank's rate", a market share "from experience", a competitor, supplier or permit the thesis never names) is `OUTSIDE-THESIS`. Tell the student to point to where the thesis says it, or to say plainly that it is not documented.
- A figure from the wrong year or the wrong scenario (year 5 sales given as year 1, the pessimistic NPV as the expected one) is `NUMBER-MISMATCH`.
