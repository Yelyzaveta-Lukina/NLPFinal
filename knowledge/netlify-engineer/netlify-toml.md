# netlify.toml

Source: https://docs.netlify.com/build/configure-builds/file-based-configuration/

- Lives in the repo root (or the base directory in monorepos).
- **Settings in `netlify.toml` override the Netlify UI.**

## [build]

Keys: `base`, `publish`, `command`, `environment`, `processing`, `ignore`
(a command that decides whether to rebuild).

```toml
[build]
  command = "npm run build"
  publish = "dist"

[build.environment]
  VARIABLE = "value"
```

## Deploy contexts

- `[context.production]` — production branch
- `[context.deploy-preview]` — pull/merge requests
- `[context.branch-deploy]` — other branches

```toml
[context.production]
  publish = "output/"
  command = "make publish"

[context.deploy-preview]
  publish = "dist/"
```

## Headers and redirects

```toml
[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"

[[redirects]]
  from = "/old-path"
  to = "/new-path"
  status = 301
  force = false
```

## Project file

```toml
[build]
  command = "python pipeline/build.py"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.12"

[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"

[[headers]]
  for = "/data/*"
  [headers.values]
    Cache-Control = "public, max-age=3600"
```

`nltk_data/` is vendored in the repo, so no downloader step is needed
(`build.py` sets `nltk.data.path`).
