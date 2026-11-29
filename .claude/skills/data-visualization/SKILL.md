---
name: data-visualization
description: "Chart and table rules for the dashboard: horizontal sorted bars for ranked skills, companies, titles and locations; stacked bars for required vs preferred; Chart.js indexAxis 'y'; units and sample size on every chart; accessible text alternatives. Use when designing or building charts or report figures."
user-invocable: false
metadata:
  roster-id: S10
  owner: ux-designer
---

# Data visualization (S10)

**Owner:** `ux-designer` · **Used by:** `ux-designer`, `frontend-engineer`, `eval-analyst`, `technical-writer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Ranked data → horizontal bar, sorted desc (`indexAxis: 'y'` in Chart.js). Avoid pies and word clouds.
- Required vs preferred → 100% stacked horizontal bars.
- Label units ("% of postings") and show "N = 3,000 postings" on each chart.
- One color per meaning, consistent across views; colorblind-safe palette; never color-only encoding.
- Each canvas: `role="img"` + `aria-label` with the top values, plus an equivalent data table.
- Report figures use the same numbers as `site/data/*.json`.
- References: `knowledge/ux-designer/chart-choices.md`, `knowledge/frontend-engineer/chartjs-bar.md`.
