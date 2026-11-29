# Netlify CLI

Sources: https://docs.netlify.com/api-and-cli-guides/cli-guides/get-started-with-cli/ ,
https://docs.netlify.com/api-and-cli-guides/cli-guides/local-development/

```bash
netlify build                            # run the build locally like Netlify does
netlify build --dry                      # show the steps without running them
netlify build --context deploy-preview   # use deploy-preview settings/env
netlify deploy                           # manual draft deploy
netlify deploy --alias=YOUR_ALIAS        # named draft URL
netlify dev                              # local dev server (http://localhost:8888)
netlify env:list --scope builds --context deploy-preview
```

Without a global install: `npx netlify-cli build`.

Project workflow: `netlify build` locally → check `site/` → push branch →
Deploy Preview → `test-engineer` runs Playwright against the preview URL →
merge to `main` → production deploy.
