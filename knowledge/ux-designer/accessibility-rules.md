# Accessibility rules

- WCAG 2.2 SC 1.4.3: text contrast ≥ **4.5:1**; large text (≥ 18 pt or 14 pt
  bold) ≥ **3:1**. Source: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- Canvas charts need `role="img"` + `aria-label`, or fallback content inside
  `<canvas>`. Source: https://www.chartjs.org/docs/latest/general/accessibility.html
- Each chart gets an equivalent data table.
- Highlights in the analyzer: color + underline/label, never color alone.
- Keyboard: every control reachable and visible focus.
