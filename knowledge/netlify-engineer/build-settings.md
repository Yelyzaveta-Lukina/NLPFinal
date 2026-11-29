# Build settings

Source: https://docs.netlify.com/build/configure-builds/overview/

- **Base directory**: where Netlify looks for dependency files
  (`package.json`, `requirements.txt`, `runtime.txt`, ...), installs
  dependencies, and runs the build command. Defaults to the repo root.
- **Build command**: runs in **Bash** (e.g. `python pipeline/build.py`).
- **Publish directory**: deploy-ready files, relative to the base directory.
  **Only files in this directory are deployed** → everything the browser needs
  (`data/*.json`, `patterns/*.jsonl`, `nltk_data.zip`) must be copied into `site/`.
- **Build image**: chosen under *Project configuration > Developer settings >
  Continuous deployment > Build image selection*. Current image: **Ubuntu 24.04 (Noble)**.
- **Stopping builds**: possible; then build locally with the CLI and publish
  manually.
- **Deploy logs**: for public repos, logs are public by default (anyone with a
  deploy URL). Don't print secrets or personal data in build output.
- **Build time limit**: not stated on this page. Historically 15 minutes by
  default — check the team's plan settings; our build (~2 min) is far below it.
