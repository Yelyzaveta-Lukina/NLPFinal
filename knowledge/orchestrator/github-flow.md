# GitHub flow

Source: https://docs.github.com/en/get-started/using-github/github-flow

1. **Branch** with a short descriptive name (`feat/nltk-collocations`).
2. **Commit** isolated, complete changes with descriptive messages; one branch
   per unrelated change.
3. **Open a PR**: summary, problem solved, linked issues; draft PRs for early feedback.
4. **Address review** by pushing more commits.
5. **Merge** when approved and checks pass (Netlify Deploy Preview + tests).
6. **Delete the branch**.

Project: Netlify builds a Deploy Preview for every PR — that preview is the
test environment. Only the human (project lead) approves merges to `main`.
