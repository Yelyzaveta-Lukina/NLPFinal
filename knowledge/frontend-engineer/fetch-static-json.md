# Fetching static JSON

Source: https://developer.mozilla.org/en-US/docs/Web/API/Fetch_API/Using_Fetch

- `fetch(url)` returns a Promise of a `Response`.
- **`fetch()` only rejects on network errors** — a 404 still resolves. Always
  check `response.ok` (status 200–299) / `response.status`.
- `await response.json()` parses the body; `await response.arrayBuffer()`
  gets bytes (used for `nltk_data.zip` in the worker).

```javascript
async function getData() {
  const url = "https://example.org/products.json";
  try {
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`Response status: ${response.status}`);
    }

    const result = await response.json();
    console.log(result);
  } catch (error) {
    console.error(error.message);
  }
}
```

Project rules: use **relative** URLs (`data/top_skills.json`) so Deploy
Previews work; load all dashboard files in parallel with `Promise.all`; check
`schema_version` from `data/meta.json` and show a clear error state if it
doesn't match what the page expects.
