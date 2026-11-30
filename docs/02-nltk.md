# 02 — What NLTK does best in the Job Posting Skills Finder

> Role in the app: **statistics over the corpus.** NLTK owns tokenizing, stopword
> filtering, word/skill frequency, and collocation (bigram/trigram) discovery —
> the "most in-demand skills" and "common skill phrases" panels.

**Version decision:** the build pins **`nltk==3.9.4`**, the same version Pyodide
ships as a built-in package (see [05-netlify-architecture.md](05-netlify-architecture.md)),
so build-time and in-browser results are identical. Recipes verified locally on
NLTK 3.9.4 / Python 3.12 and NLTK 3.10.4 / Python 3.13 (Nov 2026).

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
| `punkt_tab` | `word_tokenize`, `sent_tokenize` | ~4.3 MB zip for all languages; the vendored zip keeps only `punkt_tab/english/` (103 KB). **Since NLTK 3.8.2 it is `punkt_tab`, not `punkt`** (the pickle-based `punkt` was removed for security). Old tutorials that say `nltk.download('punkt')` will fail. |
| `stopwords` | stopword filtering | English list = 198 words; vendored English-only zip is 1 KB |
| `vader_lexicon` (optional) | VADER tone score | 90 KB, MIT; vendored |
| `wordnet` (optional, not vendored) | `WordNetLemmatizer` | only if NLTK lemmatizing is wanted; spaCy lemmas are better here |

The repo **vendors** an English-only `nltk_data/` folder (see `nltk_data/README.md`):
`corpora/stopwords.zip`, `tokenizers/punkt_tab.zip`, `sentiment/vader_lexicon.zip`
(~195 KB total). NLTK reads the zips directly, so neither the build nor the browser
downloads anything:

```python
from pathlib import Path
import nltk
nltk.data.path[:] = [str(Path(__file__).resolve().parents[1] / "nltk_data")]   # replace, don't insert: see analyzer.init()
```

To rebuild the folder (only if a package must change), download with
`python -m nltk.downloader -d /tmp/nd punkt_tab stopwords vader_lexicon` and
re-zip only the English parts.

> **Gotcha if anyone upgrades to NLTK 3.10.x:** NLTK 3.10 adds a `pathsec`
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

from nltk.tokenize import sent_tokenize, word_tokenize

def sentences(text):
    # one token list per sentence; keep stopwords so they act as gaps
    for s in sent_tokenize(text):
        yield [t.lower() for t in word_tokenize(s) if t.isalpha()]

docs = [s for post in postings for s in sentences(post["description"])]

bf = BigramCollocationFinder.from_documents(docs)   # no pairs across sentences/postings
bf.apply_freq_filter(5)                 # drop rare pairs — PMI loves rare noise
bf.apply_word_filter(lambda w: w in STOP or len(w) < 2)   # stopwords removed AFTER pairing
bigrams = bf.nbest(BigramAssocMeasures.likelihood_ratio, 50)

tf = TrigramCollocationFinder.from_documents(docs)
tf.apply_freq_filter(5)
tf.apply_word_filter(lambda w: w in STOP)
trigrams = tf.nbest(TrigramAssocMeasures.likelihood_ratio, 30)
```

**Two traps this avoids (both verified locally on NLTK 3.9.4):**
- Removing stopwords *before* pairing glues words across them:
  "machine learning **and** project management" produced the fake pair
  `('learning', 'project')`.
- One token stream for all postings creates pairs across boundaries: the end of
  one posting ("Python required") plus the start of the next gave `('required', 'python')`.

With `from_documents` + `apply_word_filter`, a 3-posting toy sample gives
`[('machine','learning'), ('project','management'), ('python','required')]`, and
trigrams give `('software','development','life')`, `('development','life','cycle')`.
Use `tokens()` from 3.1 (stopwords removed) only for `FreqDist` counts.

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
