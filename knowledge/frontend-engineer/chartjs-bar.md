# Chart.js bar charts

Source: https://www.chartjs.org/docs/latest/charts/bar.html

- Config needs `type: 'bar'`, `data.labels`, `data.datasets`.
- **Horizontal bars: `options.indexAxis: 'y'`** (default `'x'`). Use horizontal
  bars for ranked skills — long labels stay readable.
- Dataset options: `backgroundColor`, `borderWidth`, `barThickness`
  (number or `'flex'`), `maxBarThickness`.

```javascript
const config = {
  type: 'bar',
  data: data,
  options: {
    scales: {
      y: {
        beginAtZero: true
      }
    }
  },
};
```

Project version (top skills, % of postings):

```javascript
new Chart(canvas, {
  type: 'bar',
  data: { labels: skills.map(s => s.name),
          datasets: [{ label: '% of postings', data: skills.map(s => s.pct) }] },
  options: { indexAxis: 'y', scales: { x: { beginAtZero: true, max: 100 } } },
});
```

Load Chart.js from a pinned CDN URL (e.g. jsDelivr) or vendor the file in `site/vendor/`.
