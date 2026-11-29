# Chart choices

Chart.js facts (https://www.chartjs.org/docs/latest/charts/bar.html): bar
charts support horizontal orientation (`indexAxis: 'y'`), per-dataset colors,
`barThickness`/`maxBarThickness`.

| Data | Chart | Why |
|---|---|---|
| Top skills (%) | horizontal bar, sorted | long labels, easy ranking |
| Skill phrases | ranked list or horizontal bar | phrases are long text |
| Companies / titles | horizontal bar (top 20) | ranking |
| Locations | horizontal bar (a map is optional, heavier) | static-friendly |
| Required vs preferred | 100% stacked horizontal bar per skill | part-to-whole |
| Skills by title | small multiples (one bar chart per title) | comparison |

Avoid pie charts and word clouds for ranked data (hard to compare). One
color per meaning, consistent across views; label axes with units
("% of postings").
