# 02 — What NLTK does best in the Job Posting Skills Finder

> Role in the app: **statistics over the corpus.** NLTK owns tokenizing, stopword
> filtering, word/skill frequency, and collocation (bigram/trigram) discovery —
> the "most in-demand skills" and "common skill phrases" panels.

Verified locally on **NLTK 3.10.4 / Python 3.13** (Nov 2026). Pyodide ships
**NLTK 3.9.4** as a built-in package (see [05-netlify-architecture.md](05-netlify-architecture.md)),
and every API used below exists in both versions.

---

## 1. Why NLTK (and not spaCy) for this part

| Need | NLTK strength |
|---|---|
| Fast tokenizing of thousands of postings | `word_tokenize` / `RegexpTokenizer` are pure Python, no model to load |
| Stopwords | `nltk.corpus.stopwords` — curated English list (198 words), easy to extend with job-ad boilerplate |
| Frequency counts | `FreqDist`, `ConditionalFreqDist` (e.g. skill frequency *per job title*) |
| Multi-word skill discovery | `BigramCollocationFinder` / `TrigramCollocationFinder` with PMI, likelihood ratio, chi-square, t-test scoring |
| Runs in the browser | NLTK is a **built-in Pyodide package** — spaCy is not |

spaCy can count tokens too, but NLTK's `collocations` module has no spaCy
equivalent: it is the textbook tool for finding phrases like *machine learning*,
*project management*, *data visualization*, *customer service* statistically,
without a hand-written list.

## 2. Required NLTK data packages

| Resource | Used by | Notes |
|---|---|---|
| `punkt_tab` | `word_tokenize`, `sent_tokenize` | ~4 MB zip for all languages; only `punkt_tab/english/` is needed (ship just that to the browser). **Since NLTK 3.8.2 it is `punkt_tab`, not `punkt`** (the pickle-based `punkt` was removed for security). Old tutorials that say `nltk.download('punkt')` will fail. |
| `stopwords` | stopword filtering | ~40 KB zip; English list = 198 words |
| `wordnet` (optional) | `WordNetLemmatizer` | only if NLTK lemmatizing is wanted; spaCy lemmas are better here |

Download into a project-local folder so builds are reproducible:

```bash
python -m nltk.downloader -d ./nltk_data punkt_tab stopwords
```

```python
import nltk
nltk.data.path.insert(0, "./nltk_data")   # or set NLTK_DATA=./nltk_data
```

> **Gotcha found while testing (NLTK 3.10.x):** NLTK now has a `pathsec`
> SSRF guard that **refuses to download through an HTTP proxy** ("Security
> Violation … refusing a proxied fetch"). Netlify's build image normally has no
> proxy, but sandboxed/cloud dev environments do. Fix: set
> `NLTK_ALLOW_PROXIED_URLOPEN=1` for the download step only, or vendor the
> `nltk_data/` files into the repo (they are small) — vendoring is recommended
> because the browser (Pyodide) build needs the same files anyway.

## 3. Recipes for this app (tested)

### 3.1 Tokenize + clean

```python
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

STOP = set(stopwords.words("english")) | {
    # job-ad boilerplate that would otherwise dominate the counts
    "experience", "work", "team", "ability", "strong", "skills", "job", "role",
    "position", "candidate", "company", "including", "required", "preferred",
    "years", "year", "must", "will", "us", "opportunity", "benefits",
}

def tokens(text: str) -> list[str]:
    return [t.lower() for t in word_tokenize(text)
            if t.isalpha() and t.lower() not in STOP]
```

Tip: `word_tokenize` keeps `C++`, `.NET`, `Node.js`, `CI/CD` as single tokens
but splits `C#` into `C` + `#` (verified) — and the `isalpha()` filter above then
drops all of them. Protect them first with a `RegexpTokenizer` / `MWETokenizer`, or
(better) let spaCy's matcher find them and only use NLTK for open-vocabulary
words.

```python
from nltk.tokenize import MWETokenizer
mwe = MWETokenizer([("machine", "learning"), ("project", "management"),
                    ("power", "bi"), ("c", "#")], separator=" ")
mwe.tokenize(["machine", "learning", "and", "power", "bi"])
# ['machine learning', 'and', 'power bi']
```

### 3.2 Word / skill frequency

```python
from nltk import FreqDist, ConditionalFreqDist

fd = FreqDist(tok for post in postings for tok in tokens(post["description"]))
fd.most_common(25)

# Frequency of a skill per job title (feeds "skills by role" chart)
cfd = ConditionalFreqDist(
    (post["title_normalized"], skill)
    for post in postings for skill in post["skills"])   # skills from spaCy matcher
cfd["data analyst"].most_common(10)
```

Count **document frequency** (number of postings that mention a skill) rather
than raw token count for "in-demand" — a posting that repeats "Python" 6 times
should count once: `FreqDist(s for p in postings for s in set(p["skills"]))`.
Report it as "% of postings mentioning X".

### 3.3 Collocations — the "common skill phrases" feature

```python
from nltk.collocations import (BigramCollocationFinder, BigramAssocMeasures,
                               TrigramCollocationFinder, TrigramAssocMeasures)

words = [t for post in postings for t in tokens(post["description"])]

bf = BigramCollocationFinder.from_words(words, window_size=2)
bf.apply_freq_filter(5)                 # drop rare pairs — PMI loves rare noise
bigrams = bf.nbest(BigramAssocMeasures.likelihood_ratio, 50)
# e.g. [('machine','learning'), ('project','management'), ...]

tf = TrigramCollocationFinder.from_words(words)
tf.apply_freq_filter(5)
trigrams = tf.nbest(TrigramAssocMeasures.likelihood_ratio, 30)
```

Verified output on a 2-posting toy sample after `apply_freq_filter(2)`:
`[('project', 'management'), ('machine', 'learning')]`.

Measure choice (important for the report):

| Measure | Behaviour | Use for |
|---|---|---|
| `raw_freq` | most frequent pairs | baseline, but dominated by boilerplate ("equal opportunity") |
| `pmi` | strongly associated pairs; **over-rewards rare pairs** | only with a high `apply_freq_filter` |
| `likelihood_ratio` | robust on sparse data | **recommended default** |
| `chi_sq`, `student_t` | alternatives | comparison table in the write-up |

Extra filters that help a lot:

```python
bf.apply_word_filter(lambda w: w in STOP or len(w) < 2)
bf.apply_ngram_filter(lambda a, b: (a, b) in {("equal", "opportunity"), ("job", "type")})
```

Build a corpus-wide boilerplate list (EEO statements, "full time", "apply now",
"competitive salary") — job postings are full of legal text that otherwise wins
every collocation ranking.

### 3.4 Feeding results back to spaCy

The strongest design uses NLTK collocations as **candidate skill phrases**: take
the top N bigrams/trigrams, keep the ones a human (or a skills taxonomy, see
[04-dataset.md](04-dataset.md)) confirms are skills, and add them as patterns to
spaCy's `PhraseMatcher`/`EntityRuler`. This is the cleanest "NLTK + spaCy
together" story for the project: NLTK *discovers* phrases statistically, spaCy
*recognizes* them in context.

## 4. Other NLTK features worth considering

- `nltk.ngrams` + `FreqDist` — plain n-gram counts for a word-cloud.
- `nltk.Text(words).concordance("kubernetes")` — keyword-in-context view of how
  a skill is described (nice UI detail: "show me sentences mentioning X").
- `nltk.pos_tag` — needs `averaged_perceptron_tagger_eng`; redundant because
  spaCy does POS better. Skip.
- `PorterStemmer`/`SnowballStemmer` — avoid for display (stems like "manag" are
  ugly); use spaCy lemmas instead.
- `nltk.sentiment.vader` — off-topic for skills, but could score "tone" of
  postings as a stretch feature.

## 5. Division of labor summary

| Task | NLTK | spaCy |
|---|---|---|
| Tokenize for counting | ✅ | |
| Stopwords + boilerplate removal | ✅ | |
| Skill/word frequency, per-title frequency | ✅ (`FreqDist`, `ConditionalFreqDist`) | |
| Discover multi-word phrases | ✅ (collocations) | |
| Recognize known skills/titles in context | | ✅ (PhraseMatcher/EntityRuler) |
| Companies, locations | | ✅ (NER) |
| Lemmas, noun chunks, dependencies | | ✅ |

## Sources

- NLTK collocations how-to: https://www.nltk.org/howto/collocations.html
- NLTK book ch. 1 & 3 (FreqDist, tokenizing): https://www.nltk.org/book/
- NLTK data / downloader: https://www.nltk.org/data.html
- `punkt_tab` change (NLTK 3.8.2+ release notes): https://github.com/nltk/nltk/blob/develop/ChangeLog
