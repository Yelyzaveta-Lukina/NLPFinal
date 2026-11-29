# Kaggle CLI

Source: https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md
(+ `kaggle datasets download --help`, run locally Nov 2026)

## Install

```bash
pipx install kaggle        # recommended (or: uv tool install kaggle)
pip install kaggle         # alternative
```

Locally, a plain `pip install kaggle` also needed `pip install six` before the
CLI would start.

## Authenticate

- Env var: `export KAGGLE_API_TOKEN=xxxxxxxxxxxxxx`
- Or token file `~/.kaggle/access_token` (legacy: `~/.kaggle/kaggle.json`).
- Create the token in Kaggle > Settings > API. **Never commit it**; never put it
  in Netlify — downloads happen once, locally.

## Download (verified `--help` output)

```text
usage: kaggle datasets download [-h] [-f FILE_NAME] [-p PATH] [-w] [--unzip] [-o] [-q] [dataset]
  dataset        <owner>/<dataset-name>
  -f, --file     single file (see: kaggle datasets files <dataset>)
  -p, --path     target folder (default: cwd)
  --unzip        unzip and delete the zip
  -o, --force    force re-download
```

```bash
kaggle datasets download arshkon/linkedin-job-postings -p data/raw --unzip
```

Note: the dataset is a **positional** argument; old guides use `-d`.
`data/raw/` must be in `.gitignore`.
