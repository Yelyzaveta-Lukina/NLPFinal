# Collocations (bigrams / trigrams)

Source: https://www.nltk.org/howto/collocations.html

## Finders and methods

- `BigramCollocationFinder.from_words(tokens, window_size=2)`
- `TrigramCollocationFinder.from_words(tokens, window_size=3)`
- `QuadgramCollocationFinder.from_words(tokens)`
- `BigramCollocationFinder.from_documents(documents)` — one token list per
  document; **no n-grams across document boundaries** (also on Trigram/Quadgram finders)
- `BigramCollocationFinder(word_fd, bigram_fd)` (build from existing FreqDists)
- `apply_freq_filter(n)` — drop n-grams seen fewer than n times
- `apply_word_filter(fn)` — drop n-grams containing a word where `fn(w)` is True
- `apply_ngram_filter(fn)` — drop n-grams where `fn(w1, w2, ...)` is True
- `nbest(score_fn, n)` — top n n-grams
- `score_ngrams(score_fn)` — all n-grams with scores, sorted
- `above_score(score_fn, min_score)`

## Association measures

`BigramAssocMeasures`, `TrigramAssocMeasures`, `QuadgramAssocMeasures`. The howto
uses `pmi`, `likelihood_ratio`, `chi_sq`, `student_t`, `raw_freq`. Verified
locally, `BigramAssocMeasures` also has `dice`, `fisher`, `jaccard`, `mi_like`,
`phi_sq`, `poisson_stirling`.

## Examples (verbatim)

```python
>>> import nltk
>>> from nltk.collocations import *
>>> bigram_measures = nltk.collocations.BigramAssocMeasures()
>>> trigram_measures = nltk.collocations.TrigramAssocMeasures()
>>> finder = BigramCollocationFinder.from_words(
...     nltk.corpus.genesis.words('english-web.txt'))
>>> finder.nbest(bigram_measures.pmi, 10)
[('Allon', 'Bacuth'), ('Ashteroth', 'Karnaim'), ...]
>>> finder.apply_freq_filter(3)
>>> finder.nbest(bigram_measures.pmi, 10)
[('Beer', 'Lahai'), ('Lahai', 'Roi'), ('gray', 'hairs'), ...]

>>> finder = BigramCollocationFinder.from_words(
...     nltk.corpus.genesis.words('english-web.txt'),
...     window_size = 20)
>>> finder.apply_freq_filter(2)
>>> ignored_words = nltk.corpus.stopwords.words('english')
>>> finder.apply_word_filter(lambda w: len(w) < 3 or w.lower() in ignored_words)
>>> finder.nbest(bigram_measures.likelihood_ratio, 10)
```

## Lessons for this project

- The docs' own example shows **PMI without a frequency filter returns rare
  noise** (names that occur once). Always `apply_freq_filter` first.
- Use `likelihood_ratio` as the default ranking; show `pmi`/`chi_sq`/`raw_freq`
  side by side in the evaluation write-up.
- Keep `window_size=2` for skill phrases (adjacent words only).
- **Feed sentences as documents** (`from_documents`, one list per sentence) so
  no pair crosses a sentence or posting boundary.
- **Keep stopwords in the tokens, then `apply_word_filter`.** Verified locally
  (NLTK 3.9.4): filtering stopwords first turned "machine learning **and**
  project management" into the fake pair `('learning', 'project')`, and a single
  stream of all postings produced `('required', 'python')` across two postings.
  The fixed recipe returned only `('machine','learning')`,
  `('project','management')`, `('python','required')`.
- Full recipe: `docs/02-nltk.md` §3.3.
