# NLTK tokenizers

Source: https://www.nltk.org/api/nltk.tokenize.html

## Signatures

- `nltk.tokenize.word_tokenize(text, language='english', preserve_line=False)`
- `nltk.tokenize.sent_tokenize(text, language='english')`
- `word_tokenize` **needs the Punkt sentence models**. Since NLTK 3.8.2 the
  resource is named **`punkt_tab`** (the pickled `punkt` was removed).

## Other tokenizers in `nltk.tokenize`

`RegexpTokenizer`, `WhitespaceTokenizer`, `WordPunctTokenizer`
(`wordpunct_tokenize`), `TreebankWordTokenizer`, `TreebankWordDetokenizer`,
`TweetTokenizer`, `MWETokenizer` (multi-word expressions), `ToktokTokenizer`,
`PunktSentenceTokenizer` / `PunktTokenizer`, `LineTokenizer`, `BlanklineTokenizer`,
`SpaceTokenizer`, `TabTokenizer`, `CharTokenizer`, `SyllableTokenizer`,
`TextTilingTokenizer`, `SExprTokenizer`.

## Examples (verbatim from the docs)

```python
>>> from nltk.tokenize import word_tokenize
>>> s = '''Good muffins cost $3.88\nin New York.  Please buy me
... two of them.\n\nThanks.'''
>>> word_tokenize(s)
['Good', 'muffins', 'cost', '$', '3.88', 'in', 'New', 'York', '.', 'Please', 'buy', 'me', 'two', 'of', 'them', '.', 'Thanks', '.']

>>> from nltk.tokenize import wordpunct_tokenize
>>> wordpunct_tokenize(s)
['Good', 'muffins', 'cost', '$', '3', '.', '88', 'in', 'New', 'York', '.', 'Please', 'buy', 'me', 'two', 'of', 'them', '.', 'Thanks', '.']

>>> from nltk.tokenize import sent_tokenize, word_tokenize
>>> sent_tokenize(s)
['Good muffins cost $3.88\nin New York.', 'Please buy me\ntwo of them.', 'Thanks.']

>>> from nltk.tokenize import WhitespaceTokenizer
>>> list(WhitespaceTokenizer().span_tokenize(s))
[(0, 4), (5, 12), (13, 17), ...]
```

## Project notes (verified locally; identical on NLTK 3.9.4 and 3.10.4)

- `word_tokenize("Experience with C++, C#, .NET, Node.js and CI/CD.")` →
  `['Experience', 'with', 'C++', ',', 'C', '#', ',', '.NET', ',', 'Node.js', 'and', 'CI/CD', '.']`
  — `C#` is split; filtering with `str.isalpha()` drops all symbol skills.
- `MWETokenizer([("machine","learning"),("power","bi")], separator=" ")` joins
  `['machine','learning']` → `['machine learning']`.
- Use `span_tokenize` when the UI must highlight words in the original text.
