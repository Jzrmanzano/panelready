# Intake: feasibility studies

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
