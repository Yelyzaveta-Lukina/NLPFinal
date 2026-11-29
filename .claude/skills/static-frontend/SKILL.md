---
name: static-frontend
description: "Conventions for the static site in site/: semantic HTML, CSS, vanilla ES modules, fetch of relative JSON paths with ok checks, loading/error/empty states, responsive at 360 px, WCAG AA, no build step required. Use for any change in site/."
user-invocable: false
metadata:
  roster-id: S9
  owner: frontend-engineer
---

# Static frontend (S9)

**Owner:** `frontend-engineer` · **Used by:** `ux-designer`, `pyodide-engineer`, `frontend-engineer`

Standing rules for this project. The owner sets the standard and reviews others' work in this area.

- Plain HTML/CSS/ES modules; no framework or bundler unless orchestrator approves. Vendor or pin CDN libraries (Chart.js).
- Fetch **relative** paths (`data/top_skills.json`); `fetch` only rejects on network errors, so check `response.ok`.
- Every view has loading, empty and error states; check `meta.json.schema_version`.
- Layout works from 360 px; keyboard reachable; visible focus; contrast ≥ 4.5:1.
- The analyzer UI talks to the Pyodide worker only through the message protocol; never touches Python directly.
- No analytics, cookies or third-party calls except the pinned Pyodide/Chart.js CDNs.
- References: `knowledge/frontend-engineer/`.
