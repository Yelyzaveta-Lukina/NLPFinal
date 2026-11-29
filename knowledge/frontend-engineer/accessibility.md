# Accessible charts and contrast

Sources: https://www.chartjs.org/docs/latest/general/accessibility.html ,
https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html

## Canvas charts

Canvas content is invisible to screen readers. Add ARIA or fallback content:

```html
<canvas id="goodCanvas1" width="400" height="100" aria-label="Hello ARIA World" role="img"></canvas>

<canvas id="okCanvas2" width="400" height="100">
    <p>Hello Fallback World</p>
</canvas>
```

Project rule: every chart also has a visible or `<details>` **data table**
with the same numbers, and an `aria-label` that names the top 3 values.

## WCAG 2.2 SC 1.4.3 Contrast (Minimum), Level AA

"The visual presentation of text and images of text has a contrast ratio of
at least 4.5:1", except **large text 3:1** (≥ 18 pt, or ≥ 14 pt bold),
incidental/decorative text, and logotypes.

Also: skill highlights in the analyzer must not rely on color alone — add an
underline or label chip.
