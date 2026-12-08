# Data attribution

## `williams_table31.csv`

Component fatigue test results (moment amplitude, cycles to crack initiation, run-out flag)
for nine forged-steel and eleven cast-iron single-cylinder crankshafts, R = −0.2.

Transcribed from the published report:

> Williams, J., & Fatemi, A. (2007). *Fatigue performance comparison and life predictions of
> forged steel and ductile cast iron crankshafts* (Report I to the Forging Industry Educational
> Research Foundation and American Iron and Steel Institute). The University of Toledo.
> **Table 3.1** (report page 92).

These are experimental measurements made by the cited authors; they are reproduced here only
as input data for the censored-likelihood fit in `component_sn.py`, with the table and page
number in every row (`source`, `page`, `note` columns). The report itself is not included.
Please cite the original work when you use the numbers. If you are a rights holder and want
the table removed, open an issue.

## `inputs.csv`

Every other input value (material properties, cost model, energy intensities, test programmes
of other authors) carries its source key (`source`, matching `refs.json`), the page or table
(`page`, `note`). Values are facts taken from the cited works; check them against the
originals before reusing them.
