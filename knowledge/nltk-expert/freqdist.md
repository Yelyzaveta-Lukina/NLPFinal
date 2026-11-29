# FreqDist

Source: https://www.nltk.org/api/nltk.probability.FreqDist.html

"A frequency distribution for the outcomes of an experiment. A frequency
distribution records the number of times each outcome of an experiment has
occurred." `FreqDist` is a subclass of `collections.Counter`.

| Method | Meaning |
|---|---|
| `most_common(n=None)` | the n most common samples with counts, most → least |
| `N()` | total number of sample outcomes recorded |
| `B()` | number of bins (distinct samples with count > 0) |
| `freq(sample)` | count of sample ÷ `N()` |
| `hapaxes()` | samples that occur exactly once |
| `max()` | the most frequent sample |
| `plot(*args, title='', cumulative=False, percents=False, show=True, **kwargs)` | matplotlib plot, most frequent first |
| `tabulate(*args, **kwargs)` | print a table, most frequent first |
| `r_Nr(bins=None)` | dict r → Nr (number of samples with frequency r) |

```python
>>> Counter('abracadabra').most_common(3)
[('a', 5), ('b', 2), ('r', 2)]
```

## Project usage

- **Document frequency** for "most in-demand skills": feed one `set` of skills
  per posting so each posting counts once:
  `FreqDist(s for p in postings for s in set(p["skills"]))`, then report
  `count / number_of_postings` as a percentage.
- `ConditionalFreqDist((title, skill) ...)` (same module, `nltk.probability`)
  gives skills per job title: `cfd["data analyst"].most_common(10)`.
- `plot()` needs matplotlib — don't use it in the build or browser; the
  frontend draws charts from JSON.
