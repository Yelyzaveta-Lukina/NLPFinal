# VADER sentiment (optional stretch feature)

Source: https://www.nltk.org/howto/sentiment.html (module `nltk.sentiment.vader`)

```python
from nltk.sentiment.vader import SentimentIntensityAnalyzer
sid = SentimentIntensityAnalyzer()
ss = sid.polarity_scores(sentence)
```

- `polarity_scores()` returns a dict with keys **`neg`, `neu`, `pos`, `compound`**.
  `neg/neu/pos` are proportions that sum to ~1; `compound` is a normalized
  overall score in [-1, 1].
- Data package: **`vader_lexicon`** (~92 KB zip, goes in `nltk_data/sentiment/`).
  (Not named on the howto page; verified locally.)

Verified locally (identical scores on NLTK 3.9.4 and 3.10.4):

```text
'Great benefits and a supportive team!'                   -> compound 0.8478
'Fast-paced, high-pressure environment; must work weekends.' -> compound 0.0
```

Lesson: VADER is tuned for social-media text. It misses workplace-stress
wording ("high-pressure", "must work weekends" score neutral), so it is only a
"tone of posting" curiosity, **not** a core feature. If used, label it clearly
and ship `vader_lexicon` in the browser `nltk_data.zip` too.
