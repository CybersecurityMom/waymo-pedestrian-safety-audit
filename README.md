# Waymo’s 93% Pedestrian Injury-Crash Claim: Same Seven Crashes, Four Comparisons, Different Estimates

**Author:** Aqueelah Emanuel  
**Program:** Handshake AI Skills Studio  
**Project:** Verify a Waymo Safety Claim  
**Completed:** December 2026  
**Data coverage:** Through June 2026

**Focus areas:** AI safety evaluation, statistical claim verification, benchmark sensitivity, data quality, and evidence-based public policy.

How much of a safety claim depends on the human drivers used for comparison? I held Waymo’s seven crashes constant and changed the benchmark four ways. Across the areas studied, Waymo’s rate of crashes involving a pedestrian and a reported injury was **86.59% to 92.50% lower** than the human-driver benchmark.

[Read the one-page council briefing](briefing.pdf) · [Inspect the calculations and source rows](results.md) · [Review the Python code](audit.py)

> **Source data note**  
> I intentionally left both original CSV files out of this repository. The data come from the [Waymo Safety Impact Data Hub](https://waymo.com/safety/impact/). Download CSV 3 and CSV 4 directly from Waymo to reproduce the analysis. This repository includes my analysis, derived results and file checksums so readers can identify the exact release I used. Later releases may produce different results.

## Independent investigative questions: Beyond the headline

My approach went beyond reproducing the advertised percentage. I examined how reporting gaps, injury definitions, geographic data quality, and the boundaries of testing evidence could influence the interpretation of an autonomous vehicle safety claim. The following questions document that investigative approach, distinguishing findings supported by the available data from issues requiring additional evidence.

### 1. How does the human-driver benchmark account for injury crashes never reported to police?
The human benchmark starts with police-reported crashes. Waymo applies an underreporting adjustment to the any-injury benchmark to estimate missing crashes; those individual incidents are not directly observed. In the pedestrian rows, the adjusted benchmark is about 1.446 times the observed benchmark, with or without street matching. That corresponds to roughly 30.86% implied underreporting in these rows, close to, but not identical to, the 32% figure described in Waymo’s methodology. The files do not establish a pedestrian-specific underreporting rate for D.C.

### 2. Can a minor injury count if the person does not go to the hospital?
Yes, on the Waymo side, a documented minor injury can count without a hospital visit. A report narrative can also establish an injury when the severity is unknown. A case with no recorded injury is not an observed injury case, even if a person later experiences symptoms that never get documented.

### 3. What qualifies as a pedestrian crash, and whose injury counts?
“Pedestrian” is the crash type; “Any Injury” is the outcome. The outcome can be met by a reported injury to any road user involved. The seven are crashes, not seven confirmed pedestrian injuries. Near misses are outside this metric.

### 4. How could missing or incorrect location information affect the analysis?
A county error can shift records between county totals or change which crashes are in scope. If the error changes the assigned grid cell, it could also affect a location-weighted benchmark. I did not establish that any record was miscoded. This is a data-quality check to run against incident-level location records, not a finding from the summary table.

### 5. What can pre-launch testing tell us, and what belongs in a separate comparison?
Reviewing pre-launch testing raises a different question: what happened while the system was driving, after a safety driver took over, or only in a simulation? Those are distinct types of evidence and should not be added to this rider-only benchmark. Waymo’s [pre-launch Phoenix study](https://waymo.com/research/waymo-public-road-safety-performance-data/) distinguishes 18 actual collisions or minor contacts from 29 simulated contacts. A [2019 California DMV filing](https://www.dmv.ca.gov/portal/file/waymo-collision-report-february-10-2019-pdf/) separately documents contact after a test driver took over.

### 6. How sensitive is the advertised reduction to the choice of human-driver benchmark?
Holding the seven Waymo crashes constant, I compared four benchmark configurations. The estimated reduction ranged from 86.59% to 92.50%, demonstrating that the comparison methodology matters even when the underlying Waymo crash count does not change.

### 7. Can the published results support a prediction about pedestrian safety in Washington, D.C.?
The available comparisons describe the areas studied and use vehicle miles as the denominator. They do not establish individual pedestrian risk or forecast outcomes in Washington, D.C. Local applicability requires additional evidence.

## What changes when the benchmark changes?

The table shows the reduction in crashes per million vehicle miles relative to each human benchmark. CSV 3 uses the mileage-blended total across all locations, the Any Injury outcome and the Pedestrian conflict partner.

| Human injury data | Weighted by where Waymo drives | Without that weighting |
|---|---:|---:|
| Adjusted for underreporting | 92.50% | 90.73% |
| Observed only | 89.16% | 86.59% |

The Waymo rate stays at 0.025799 crashes per million miles. The human comparison rate changes from 0.192400 to 0.344153. A higher baseline makes the same Waymo rate look like a larger reduction. The two choices together move the estimate by **5.91 percentage points**.

That spread describes sensitivity to the benchmark. Each estimate also has its own statistical uncertainty. For example, the 92.50% estimate has a 95% confidence interval of 83.25% to 97.39%. The [results](results.md) show all four intervals.

## What a council member can say

“In the areas studied, Waymo’s rate of crashes involving pedestrians with a reported injury was about 87% to 93% lower than the human-driver benchmark, depending on how the comparison was made.”

The denominator is vehicle miles. These figures cannot tell us an individual pedestrian’s risk, who was injured, who was at fault or what would happen on D.C. streets. The briefing is a policy exercise using published data. It does not establish a causal effect.

## Two checks on the interpretation

**Does geography matter?** In CSV 4, I compared 134 San Francisco cells for observed injury crashes across all crash partners. Dividing total benchmark crashes by total human miles gives 2.76627 crashes per million miles. Weighting each cell’s human rate by its share of Waymo rider-only miles gives 3.56028. The difference illustrates how driving location affects the comparison. This example covers a broader outcome than the pedestrian analysis. The five highest-mileage cells appear in the results, with fractional benchmark counts preserved.

**Does the conclusion hold for fatal crashes?** CSV 3 records two fatal crashes across all partners in both comparisons. The dynamic comparison weights geography to reflect Waymo driving and estimates a 79.26% reduction. The non-dynamic estimate is 73.05%, with a 95% interval spanning a 10.16% increase through a 97.76% reduction. That interval includes no difference. A definitive claim about fatal crashes would overstate the evidence.

## Reproduce the audit

Use Python 3.9 or newer with the standard library. Put the two September 2020 through June 2026 exports in a local folder named `data` with their original filenames. The [checksum list](SHA256SUMS) identifies the 2022 benchmark versions, including CSV 4 v2. If the hub has rolled forward, the exact snapshot may no longer be available there.

From the repository root on macOS or Linux, run these commands.

```sh
(cd data && shasum -a 256 -c ../SHA256SUMS)
python3 audit.py data > reproduced.md
diff -u results.md reproduced.md
```

Both checksum checks should report OK. An empty diff means the displayed results match. A checksum mismatch means the input bytes differ. Check the release before interpreting any difference.

The script computes 100 × (1 − Waymo rate / human rate) and checks it against the published signed change. It reverses the signs and order of the published interval endpoints to express reductions as positive values. Row numbers count the header as row 1.

The code checks for missing or duplicate comparisons, inconsistent counts, duplicate geographic cells, invalid mileage and unexpected San Francisco coverage. A plausible but incorrect county label can still pass these checks. Independent boundary verification would require matching geographic cells to authoritative boundaries. This audit uses the supplied labels.
