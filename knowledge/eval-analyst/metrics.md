# Precision / recall / F

Source: https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html

`precision_recall_fscore_support(y_true, y_pred, *, beta=1.0, labels=None,
pos_label=1, average=None, warn_for=('precision','recall','f-score'),
sample_weight=None, zero_division='warn')`

- Precision = `tp / (tp + fp)`; Recall = `tp / (tp + fn)`; F-beta = weighted
  harmonic mean (beta > 1 favors recall); Support = count of each class in `y_true`.
- `average`: `None` (per class), `'binary'`, `'micro'` (global tp/fp/fn),
  `'macro'` (unweighted mean of classes), `'weighted'` (by support),
  `'samples'` (per instance, multilabel).
- `zero_division`: value when a denominator is 0 (`"warn"`, `0.0`, `1.0`, `np.nan`).

For extraction we compare **sets** per posting (gold skills vs predicted
skills), so compute tp/fp/fn by set operations and report **micro** P/R/F
(overall) plus per-skill/per-label tables. scikit-learn is optional — the
formulas are enough and avoid an extra build dependency.
