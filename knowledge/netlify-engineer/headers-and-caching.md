# Custom headers and caching

Sources: https://docs.netlify.com/manage/routing/headers/ ,
https://docs.netlify.com/build/caching/caching-overview/

## Headers

- Set in `netlify.toml` (`[[headers]]`, TOML array of tables, `for` + `values`)
  or in a `_headers` file in the publish directory.
- Header names are case-insensitive; paths support wildcards/placeholders.
- Headers apply only to files Netlify serves from its own store (not proxies
  or functions — irrelevant for us, we have neither).
- Headers in `netlify.toml`/`_headers` are global for all deploy contexts
  (workaround: copy a context-specific file to `_headers` in the build).
- A few headers (e.g. `Age`) are set by Netlify and can't be overridden.
- Multi-value: repeat the field in `_headers`, or use a multi-line string in TOML.

## Cache defaults for static assets

```text
Netlify-CDN-Cache-Control: public, s-maxage=31536000, must-revalidate
Cache-Control: public, max-age=0, must-revalidate
```

Netlify's CDN caches until the next deploy; browsers revalidate every time.
`Netlify-CDN-Cache-Control` targets only Netlify's CDN; `Cache-Control` also
reaches browsers. The most specific header wins.

## Project guidance

- `data/*.json`: `Cache-Control: public, max-age=3600` (changes only on deploy).
- `nltk_data.zip`, `patterns/*.jsonl`: same or longer.
- Pyodide itself comes from the jsDelivr CDN with its own caching.
- (Not from Netlify docs — general web platform knowledge, verify when used:) if a
  Content-Security-Policy is added, it must allow `https://cdn.jsdelivr.net`
  for scripts and `'wasm-unsafe-eval'` for WebAssembly, or Pyodide won't start.
