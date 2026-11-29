# Knowledge: netlify-engineer

Read every file below before answering. Notes are taken from the official
Netlify documentation (docs.netlify.com), fetched Nov 2026. Project context:
`docs/05-netlify-architecture.md`. The rule you guard: **everything runs on
Netlify — Python only at build time, static files at runtime, no servers.**

| File | Topic | Source |
|---|---|---|
| [build-settings.md](build-settings.md) | base/build command/publish, build image, logs | https://docs.netlify.com/build/configure-builds/overview/ |
| [python-and-dependencies.md](python-and-dependencies.md) | Python version, `requirements.txt`, cache, build image software | https://docs.netlify.com/build/configure-builds/manage-dependencies/ , https://docs.netlify.com/build/configure-builds/available-software-at-build-time/ |
| [netlify-toml.md](netlify-toml.md) | `netlify.toml` keys, contexts, headers, redirects | https://docs.netlify.com/build/configure-builds/file-based-configuration/ |
| [headers-and-caching.md](headers-and-caching.md) | custom headers, cache defaults | https://docs.netlify.com/manage/routing/headers/ , https://docs.netlify.com/build/caching/caching-overview/ |
| [functions-limits-and-no-python.md](functions-limits-and-no-python.md) | what Functions/Edge/Server can't do for us | https://docs.netlify.com/build/functions/configuration/ |
| [cli.md](cli.md) | `netlify build`, `netlify deploy`, `netlify dev` | https://docs.netlify.com/api-and-cli-guides/cli-guides/get-started-with-cli/ |
