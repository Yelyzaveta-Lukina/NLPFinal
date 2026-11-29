# Functions, Edge Functions, Netlify Server — and why we don't use them

Sources: https://docs.netlify.com/build/functions/configuration/ ,
https://docs.netlify.com/build/functions/get-started/ ,
https://docs.netlify.com/build/functions/scheduled-functions/ , https://docs.netlify.com/

| Runtime | Languages | Limits | Use for us? |
|---|---|---|---|
| Functions | **TypeScript/JavaScript, Go** | 1024 MB memory (configurable), **60 s** sync, **15 min** background, **6 MB** buffered payload; scheduled **30 s** | ❌ no Python, no spaCy |
| Edge Functions | TypeScript/JavaScript (Deno) | tight CPU limits | ❌ |
| Netlify Server | "long-lived **Node.js** backend", **Early Access** | — | ❌ Node only, unstable |

Netlify Support Forum confirms Python functions are not supported:
https://answers.netlify.com/t/not-able-to-deploy-python-script-on-netlify-functions/89550

**Rule:** reject any change that adds `netlify/functions/`, edge functions, a
server, or calls to an outside API. Python runs only in the build; NLTK runs in
the browser via Pyodide.
