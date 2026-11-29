// Dashboard + analyzer UI. Owned by frontend-engineer.
// Reads the static JSON written by pipeline/build.py (contract: schemas/*.schema.json).
import { initAnalyzer, analyzeText, workersSupported } from "./workerApi.mjs";

const SCHEMA_VERSION = 1;
const COLORS = { nltk: "#0072B2", spacy: "#A63D00", both: "#5B3A8E", required: "#009E73",
  preferred: "#E69F00", unspecified: "#A0A0A0", positive: "#56B4E9", neutral: "#A0A0A0", negative: "#CC79A7" };
const FILES = ["top_skills", "skill_phrases", "noun_phrases", "companies", "locations", "job_titles",
  "skills_by_title", "required_preferred", "sentiment", "top_words", "examples", "eval"];
const $ = (id) => document.getElementById(id);
const fmt = (n) => Number(n).toLocaleString("en-US");
const charts = {};
const state = { data: {}, meta: null, skillMeta: { skills: {}, job_titles: {} } };

async function getJSON(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`${path}: HTTP ${res.status}`);
  return res.json();
}

function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") e.className = v; else if (k === "text") e.textContent = v; else e.setAttribute(k, v);
  }
  for (const k of kids) e.append(k);
  return e;
}

function table(container, caption, columns, rows) {
  const t = el("table");
  t.append(el("caption", { text: caption }));
  const head = el("tr");
  columns.forEach((c) => head.append(el("th", { scope: "col", class: c.num ? "num" : "", text: c.label })));
  t.append(el("thead", {}, head));
  const body = el("tbody");
  rows.forEach((r) => {
    const tr = el("tr");
    columns.forEach((c) => tr.append(el("td", { class: c.num ? "num" : "", text: c.get(r) })));
    body.append(tr);
  });
  t.append(body);
  container.append(t);
}

function ariaTop(labels, values, unit) {
  return labels.slice(0, 3).map((l, i) => `${l} ${values[i]}${unit}`).join(", ");
}

function barChart(id, labels, values, { color, unit = "%", max, title }) {
  const canvas = $(id);
  canvas.setAttribute("aria-label", `${title}. Top values: ${ariaTop(labels, values, unit)}. Full numbers in the table below.`);
  if (!window.Chart) return;
  charts[id]?.destroy();
  charts[id] = new window.Chart(canvas, {
    type: "bar",
    data: { labels, datasets: [{ label: unit === "%" ? "% of postings" : title, data: values, backgroundColor: color, maxBarThickness: 22 }] },
    options: {
      indexAxis: "y", maintainAspectRatio: false, animation: false,
      plugins: { legend: { display: false }, tooltip: { callbacks: { label: (c) => `${c.parsed.x}${unit}` } } },
      scales: { x: { beginAtZero: true, max, title: { display: true, text: unit === "%" ? "% of postings" : title } },
        y: { ticks: { autoSkip: false } } },
    },
  });
}

function showError(msg) {
  const b = $("load-error");
  b.hidden = false;
  b.textContent = msg;
}

function cardError(cardId, file) {
  const card = $(cardId);
  if (card) card.append(el("p", { class: "banner error", text: `We couldn't load ${file}. Try reloading the page.` }));
}

// ---------- dashboard views ----------

function renderMeta(meta) {
  $("sum-n").textContent = fmt(meta.n_postings);
  if (meta.data_kind === "synthetic-demo") {
    const b = $("demo-banner");
    b.hidden = false;
    b.innerHTML = "";
    b.append(el("strong", { text: "Demo data. " }),
      `These charts use ${fmt(meta.n_postings)} fictional job postings generated for this project, not real LinkedIn postings. ` +
      "They show how the app works, not what the job market looks like. See the README to build it with the real dataset.");
    $("footer-kind").textContent = `This deployment uses synthetic demo data (${fmt(meta.n_postings)} fictional postings); ` +
      "the real dataset above is what the project is built for.";
  } else {
    $("footer-kind").textContent = `Sampled and cleaned: ${fmt(meta.n_postings)} postings. Derived data licensed under CC BY-SA 4.0.`;
  }
  const v = `spaCy ${meta.spacy_version} (${meta.spacy_model}) · NLTK ${meta.nltk_version} · built ${meta.generated_at.slice(0, 10)}`;
  $("footer-kind").append(el("br"), v);
}

function renderSkills(titleId = "") {
  const n = state.meta.n_postings;
  let rows;
  let sub;
  if (!titleId) {
    rows = state.data.top_skills.slice(0, 20).map((s) => ({ name: s.name, pct: s.pct, n: s.n_postings }));
    sub = `N = ${fmt(n)} postings. ${rows[0] ? `${rows[0].pct}% of ${fmt(n)} postings mention ${rows[0].name}.` : ""}`;
  } else {
    const t = state.data.job_titles.find((x) => x.id === titleId);
    rows = (state.data.skills_by_title[titleId] || []).map((s) => ({
      name: state.skillMeta.skills[s.id]?.name || s.id, pct: s.pct, n: Math.round((s.pct * t.n_postings) / 100) }));
    sub = `N = ${fmt(t.n_postings)} ${t.name} postings. ${rows[0] ? `${rows[0].pct}% of them mention ${rows[0].name}.` : ""}`;
  }
  $("skills-sub").textContent = sub;
  barChart("chart-skills", rows.map((r) => r.name), rows.map((r) => r.pct), { color: COLORS.both, max: 100, title: "Most in-demand skills" });
  const box = $("table-skills");
  box.innerHTML = "";
  table(box, "Skills by share of postings", [
    { label: "Skill", get: (r) => r.name }, { label: "% of postings", num: true, get: (r) => r.pct },
    { label: "Postings", num: true, get: (r) => fmt(r.n) }], rows);
}

function setupSkillFilter() {
  const sel = $("skills-title");
  const titles = state.data.job_titles.filter((t) => state.data.skills_by_title[t.id]);
  titles.forEach((t) => sel.append(el("option", { value: t.id, text: `${t.name} (${fmt(t.n_postings)})` })));
  sel.addEventListener("change", () => renderSkills(sel.value));
}

function renderPhrases() {
  const onlyKnown = $("phrases-known").checked;
  const list = $("list-phrases");
  list.innerHTML = "";
  const rows = state.data.skill_phrases.filter((p) => !onlyKnown || p.known_skill).slice(0, 20);
  if (!rows.length) list.append(el("li", { text: "No results in this sample." }));
  rows.forEach((p) => {
    const li = el("li", {}, el("strong", { text: p.phrase }), " ",
      el("span", { class: "meta", text: `seen ${fmt(p.freq)} times · score ${fmt(Math.round(p.score))}` }));
    li.append(el("span", { class: p.known_skill ? "tag known" : "tag", text: p.known_skill ? "In skill list" : "New candidate" }));
    list.append(li);
  });
}

function renderChunks() {
  const list = $("list-chunks");
  list.innerHTML = "";
  const rows = state.data.noun_phrases.slice(0, 20);
  if (!rows.length) list.append(el("li", { text: "No results in this sample." }));
  rows.forEach((p) => list.append(el("li", {}, el("strong", { text: p.phrase }), " ",
    el("span", { class: "meta", text: `${p.pct}% of postings (${fmt(p.n_postings)})` }))));
}

function renderTone() {
  const s = state.data.sentiment;
  const sign = s.mean_compound >= 0 ? "+" : "";
  $("sum-tone").textContent = `${sign}${s.mean_compound.toFixed(2)}`;
  const top = [...s.labels].sort((a, b) => b.pct - a.pct)[0];
  $("tone-sub").textContent = `N = ${fmt(s.n_postings)} postings. ${top.pct}% read as ${top.label}; average score ${sign}${s.mean_compound.toFixed(2)}.`;
  const labels = s.labels.map((x) => x.label[0].toUpperCase() + x.label.slice(1));
  const canvas = $("chart-tone");
  canvas.setAttribute("aria-label", `Tone of postings: ${s.labels.map((x) => `${x.label} ${x.pct}%`).join(", ")}.`);
  if (window.Chart) {
    charts.tone = new window.Chart(canvas, {
      type: "bar",
      data: { labels, datasets: [{ label: "% of postings", data: s.labels.map((x) => x.pct),
        backgroundColor: s.labels.map((x) => COLORS[x.label]), maxBarThickness: 28 }] },
      options: { indexAxis: "y", maintainAspectRatio: false, animation: false, plugins: { legend: { display: false } },
        scales: { x: { beginAtZero: true, max: 100, title: { display: true, text: "% of postings" } } } },
    });
  }
  const box = $("table-tone");
  table(box, "Postings by tone", [{ label: "Tone", get: (r) => r.label }, { label: "Postings", num: true, get: (r) => fmt(r.n_postings) },
    { label: "%", num: true, get: (r) => r.pct }], s.labels);
  table(box, "Average tone by job title (10+ postings)", [
    { label: "Job title", get: (r) => state.skillMeta.job_titles[r.id]?.name || r.id },
    { label: "Average score", num: true, get: (r) => r.mean_compound.toFixed(3) },
    { label: "Postings", num: true, get: (r) => fmt(r.n_postings) }], s.by_title);
}

function renderRanked(key, chartId, tableId, subId, title, color, limit = 15) {
  const all = state.data[key];
  const ner = all.filter((x) => x.source === "ner").slice(0, limit);
  const col = all.filter((x) => x.source === "column").slice(0, limit);
  const n = state.meta.n_postings;
  if (subId) $(subId).textContent = ner[0] ? `N = ${fmt(n)} postings. ${ner[0].name} is mentioned in ${ner[0].pct}% of them.` : "No results in this sample.";
  barChart(chartId, ner.map((x) => x.name), ner.map((x) => x.pct), { color, title });
  const box = $(tableId);
  const cols = [{ label: "Name", get: (r) => r.name }, { label: "% of postings", num: true, get: (r) => r.pct },
    { label: "Postings", num: true, get: (r) => fmt(r.n_postings) }];
  table(box, "Found by spaCy NER in the text", cols, ner);
  if (col.length) table(box, "From the dataset's own column (for comparison)", cols, col);
}

function renderTitles() {
  const rows = state.data.job_titles.slice(0, 15);
  const n = state.meta.n_postings;
  $("titles-sub").textContent = rows[0] ? `N = ${fmt(n)} postings. ${rows[0].pct}% are ${rows[0].name} roles.` : "No results in this sample.";
  barChart("chart-titles", rows.map((r) => r.name), rows.map((r) => r.pct), { color: COLORS.spacy, title: "Job titles" });
  table($("table-titles"), "Job titles by share of postings", [{ label: "Job title", get: (r) => r.name },
    { label: "% of postings", num: true, get: (r) => r.pct }, { label: "Postings", num: true, get: (r) => fmt(r.n_postings) }], rows);
}

function renderRequired() {
  const rows = state.data.required_preferred.slice(0, 12);
  const canvas = $("chart-required");
  canvas.setAttribute("aria-label", `Required vs nice to have. ${rows.slice(0, 3).map((r) => `${r.name}: ${r.required_pct}% required, ${r.preferred_pct}% nice to have`).join("; ")}.`);
  if (window.Chart) {
    const ds = (label, key, color) => ({ label, data: rows.map((r) => r[key]), backgroundColor: color });
    charts.required = new window.Chart(canvas, {
      type: "bar",
      data: { labels: rows.map((r) => r.name), datasets: [ds("Required", "required_pct", COLORS.required),
        ds("Nice to have", "preferred_pct", COLORS.preferred), ds("Not stated", "unspecified_pct", COLORS.unspecified)] },
      options: { indexAxis: "y", maintainAspectRatio: false, animation: false,
        scales: { x: { stacked: true, max: 100, title: { display: true, text: "% of mentions" } }, y: { stacked: true } } },
    });
  }
  table($("table-required"), "How each skill is asked for (% of its mentions)", [{ label: "Skill", get: (r) => r.name },
    { label: "Required %", num: true, get: (r) => r.required_pct }, { label: "Nice to have %", num: true, get: (r) => r.preferred_pct },
    { label: "Not stated %", num: true, get: (r) => r.unspecified_pct }, { label: "Mentions", num: true, get: (r) => fmt(r.n_mentions) }], rows);
}

function renderWords() {
  const rows = state.data.top_words.slice(0, 20);
  barChart("chart-words", rows.map((r) => r.w), rows.map((r) => r.pct), { color: COLORS.nltk, title: "Most common words" });
  table($("table-words"), "Words by share of postings", [{ label: "Word", get: (r) => r.w },
    { label: "% of postings", num: true, get: (r) => r.pct }, { label: "Postings", num: true, get: (r) => fmt(r.n_postings) }], rows);
}

async function showExample(file) {
  const view = $("example-view");
  try {
    const res = await fetch(file);
    if (!res.ok) throw new Error(res.status);
    view.innerHTML = await res.text(); // built by displacy.render, which escapes the posting text
  } catch {
    view.textContent = `We couldn't load ${file}.`;
  }
}

function renderExamples() {
  const sel = $("example-pick");
  const rows = state.data.examples;
  if (!rows.length) { $("example-view").textContent = "No examples in this build."; return; }
  rows.forEach((r) => sel.append(el("option", { value: r.file, text: `${r.title} (${r.n_skills} skills)` })));
  sel.addEventListener("change", () => showExample(sel.value));
  showExample(rows[0].file);
}

function renderEval() {
  const e = state.data.eval;
  const box = $("eval-tables");
  box.innerHTML = "";
  $("eval-intro").textContent = `Scores on ${e.gold.n_examples} hand-labelled snippets (${e.gold.n_entities} entities). ` +
    `P = precision, R = recall, F = F1. ${e.model_card.note} (model card NER F ${e.model_card.ner_f_ontonotes}).`;
  const labels = ["SKILL", "JOB_TITLE", "ORG", "GPE"];
  const row = (name, s) => ({ name, ...Object.fromEntries(labels.map((l) => [l, s.per_label[l] ? s.per_label[l].f : null])), micro: s.micro });
  const rows = [row("spaCy, EntityRuler before ner (used)", e.spacy_ruler_before_ner),
    row("spaCy, EntityRuler after ner (ablation)", e.spacy_ruler_after_ner),
    row("Browser pattern matcher (analyzer)", e.browser_phrase_matcher)];
  const f = (v) => (v === null || v === undefined ? "—" : v.toFixed(2));
  table(box, "F1 by label", [{ label: "Setup", get: (r) => r.name }, ...labels.map((l) => ({ label: l, num: true, get: (r) => f(r[l]) })),
    { label: "Micro P", num: true, get: (r) => f(r.micro.p) }, { label: "Micro R", num: true, get: (r) => f(r.micro.r) },
    { label: "Micro F", num: true, get: (r) => f(r.micro.f) }], rows);
  const meas = Object.entries(e.collocation_measures).map(([m, v]) => ({ m, ...v }));
  table(box, "NLTK collocation measures: share of the top 20 bigrams that are real skill phrases", [
    { label: "Measure", get: (r) => r.m }, { label: "Precision@20", num: true, get: (r) => f(r.precision_at_20) },
    { label: "Examples that are not skills", get: (r) => r.not_skill_phrases.slice(0, 4).join(", ") }], meas);
}

// ---------- analyzer UI ----------

const SAMPLE = `Senior Data Analyst — Remote (United States)
We are hiring a Senior Data Analyst to join our analytics team.
What you will do:
• Build dashboards in Tableau and Power BI for business stakeholders.
• Write SQL queries and Python scripts to clean and analyze data.
• Present findings with clear data visualization.
What you bring:
• 3+ years of experience with SQL and Python is required.
• Strong communication and problem solving skills.
• Experience with machine learning or A/B testing is a plus.
We offer a friendly, supportive team and great benefits!`;

function setStatus(text, stateName) {
  const s = $("analyzer-status");
  s.textContent = text;
  s.dataset.state = stateName;
}

let progressStep = 0;
function startLoading() {
  if (!workersSupported()) {
    setStatus("Your browser doesn't support Web Workers, so the live analyzer can't run.", "error");
    return Promise.reject(new Error("no workers"));
  }
  const bar = $("analyzer-progress");
  bar.hidden = false;
  setStatus("Loading Python in your browser…", "loading");
  const p = initAnalyzer((step) => {
    progressStep += 1;
    bar.value = Math.min(progressStep, 4);
    setStatus(`Loading Python in your browser… ${step}`, "loading");
  });
  p.then((v) => {
    bar.value = 4;
    bar.hidden = true;
    $("btn-retry").hidden = true;
    setStatus(`Ready. Paste a posting and press Analyze. (Pyodide ${v.pyodide}, NLTK ${v.nltk}, loaded in ${(v.load_ms / 1000).toFixed(1)} s)`, "ready");
    $("analyzer-status").dataset.nltk = v.nltk;
  }).catch((err) => {
    bar.hidden = true;
    progressStep = 0;
    $("btn-retry").hidden = false;
    setStatus("We couldn't load Python in your browser. Your browser may be offline, blocking the Pyodide download " +
      "(cdn.jsdelivr.net), or too old. The dashboard above still works.", "error");
    console.error("Analyzer failed to load:", err);
  });
  return p;
}

function highlight(text, spans) {
  const box = $("res-text");
  box.innerHTML = "";
  let pos = 0;
  [...spans].sort((a, b) => a.start - b.start).forEach((s) => {
    if (s.start < pos) return;
    box.append(text.slice(pos, s.start));
    const m = el("mark", { class: `hl ${s.kind}`, "data-label": s.kind === "skill" ? "skill" : "title", title: s.name, text: text.slice(s.start, s.end) });
    box.append(m);
    pos = s.end;
  });
  box.append(text.slice(pos));
}

function renderResult(r) {
  $("results").hidden = false;
  const sk = state.skillMeta.skills;
  const tt = state.skillMeta.job_titles;
  highlight(r.text, [...r.skills.map((s) => ({ ...s, kind: "skill", name: sk[s.id]?.name || s.id })),
    ...r.titles.map((s) => ({ ...s, kind: "title", name: tt[s.id]?.name || s.id }))]);
  const found = [...new Set(r.skills.map((s) => s.id))];
  const ul = $("res-skills");
  ul.innerHTML = "";
  if (!found.length) ul.append(el("li", { text: "No skills from the list found." }));
  found.forEach((id) => ul.append(el("li", { text: sk[id]?.name || id })));
  const missing = state.data.top_skills ? state.data.top_skills.filter((s) => !found.includes(s.id)).slice(0, 10) : [];
  const mul = $("res-missing");
  mul.innerHTML = "";
  missing.forEach((s) => mul.append(el("li", { text: `${s.name} (${s.pct}%)` })));
  const t = r.sentiment;
  $("res-tone").textContent = `${t.label[0].toUpperCase()}${t.label.slice(1)} (${t.compound >= 0 ? "+" : ""}${t.compound.toFixed(2)})`;
  const ow = $("res-words");
  ow.innerHTML = "";
  r.tokens_top.slice(0, 12).forEach((x) => ow.append(el("li", { text: `${x.w} (${x.n})` })));
  const ob = $("res-bigrams");
  ob.innerHTML = "";
  if (!r.bigrams.length) ob.append(el("li", { text: "No phrase appears twice — try a longer posting." }));
  r.bigrams.forEach((b) => ob.append(el("li", { text: `${b.a} ${b.b} (${b.n})` })));
  $("res-meta").textContent = `${fmt(r.n_sentences)} sentences, ${fmt(r.n_tokens)} words analyzed.` +
    (r.truncated ? " Only the first 20,000 characters were analyzed." : "");
}

function setupAnalyzer() {
  const input = $("posting-input");
  const btn = $("btn-analyze");
  const count = () => { $("char-count").textContent = `${fmt(input.value.length)} / 20,000 characters`; };
  input.addEventListener("input", count);
  input.addEventListener("focus", () => startLoading().catch(() => {}), { once: true });
  $("btn-example").addEventListener("click", () => { input.value = SAMPLE; count(); startLoading().catch(() => {}); });
  $("btn-clear").addEventListener("click", () => { input.value = ""; count(); $("results").hidden = true; });
  $("btn-retry").addEventListener("click", () => startLoading().catch(() => {}));
  btn.addEventListener("click", async () => {
    const text = input.value.trim();
    if (!text) { setStatus("Paste a job posting first.", $("analyzer-status").dataset.state === "ready" ? "ready" : "idle"); return; }
    btn.disabled = true;
    try {
      await startLoading();
      setStatus("Analyzing…", "busy");
      const r = await analyzeText(text);
      renderResult(r);
      setStatus(r.truncated ? "Done. Only the first 20,000 characters were analyzed." : "Done. Results are below.", "ready");
    } catch (err) {
      if ($("analyzer-status").dataset.state !== "error") setStatus(`Something went wrong while analyzing: ${err.message}`, "error");
    } finally {
      btn.disabled = false;
    }
  });
}

// ---------- boot ----------

async function main() {
  setupAnalyzer();
  let meta;
  try {
    meta = await getJSON("data/meta.json");
  } catch (err) {
    showError("We couldn't load the dashboard data (data/meta.json). If you're running locally, run python pipeline/build.py first.");
    return;
  }
  if (meta.schema_version !== SCHEMA_VERSION) {
    showError(`This page expects data version ${SCHEMA_VERSION} but found ${meta.schema_version}. Rebuild the site.`);
    return;
  }
  state.meta = meta;
  renderMeta(meta);
  const [results, skillMeta] = await Promise.all([
    Promise.allSettled(FILES.map((f) => getJSON(`data/${f}.json`))),
    getJSON("patterns/skill_meta.json").catch(() => ({ skills: {}, job_titles: {} })),
  ]);
  state.skillMeta = skillMeta;
  results.forEach((r, i) => { if (r.status === "fulfilled") state.data[FILES[i]] = r.value; });
  const views = [
    ["top_skills", "card-skills", () => { $("sum-skills").textContent = fmt(state.data.top_skills.length); renderSkills(); }],
    ["job_titles", "card-titles", () => { renderTitles(); if (state.data.skills_by_title) setupSkillFilter(); }],
    ["skill_phrases", "card-phrases", () => { renderPhrases(); $("phrases-known").addEventListener("change", renderPhrases); }],
    ["noun_phrases", "card-chunks", renderChunks],
    ["sentiment", "card-tone", renderTone],
    ["companies", "card-companies", () => renderRanked("companies", "chart-companies", "table-companies", "companies-sub", "Companies mentioned", COLORS.spacy)],
    ["locations", "card-locations", () => renderRanked("locations", "chart-locations", "table-locations", "locations-sub", "Locations mentioned", COLORS.spacy)],
    ["required_preferred", "card-required", renderRequired],
    ["top_words", "card-words", renderWords],
    ["examples", "card-examples", renderExamples],
    ["eval", "card-eval", renderEval],
  ];
  for (const [file, card, fn] of views) {
    if (!state.data[file]) { cardError(card, `data/${file}.json`); continue; }
    try { fn(); } catch (err) { console.error(err); cardError(card, `data/${file}.json`); }
  }
  document.body.dataset.ready = "true";
}

main();
