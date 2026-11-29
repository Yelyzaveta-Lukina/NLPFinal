"""Generate the SYNTHETIC demo sample ``data/postings_sample.csv.gz``.

Owned by data-engineer. Why this exists: the real Kaggle dataset ("LinkedIn
Job Postings (2023-2024)" by arshkon, CC BY-SA 4.0) needs a Kaggle API token
to download, and none is available where this project was built. So the
committed sample is **fictional**: postings composed from templates, with
fictional company names, real US city names, and the skills/titles from
``patterns/``. It is labelled synthetic in ``data/README.md``,
``data/sample_info.json``, ``site/data/meta.json`` and the UI.

To use the real data instead, download ``postings.csv`` and run
``scripts/make_sample.py`` (see ``data/README.md``).

Usage: ``python scripts/make_demo_sample.py [--n 1000] [--seed 42]``
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

COMPANIES = [
    "Northwind Analytics", "Contoso Health", "Fabrikam Systems", "Adventure Works",
    "Tailspin Labs", "Wide World Importers", "Lucerne Financial", "Proseware",
    "Litware", "Woodgrove Bank", "Coho Logistics", "Fourth Coffee", "Alpine Ski House",
    "Blue Yonder Airlines", "Humongous Insurance", "Trey Research", "VanArsdel",
    "Wingtip Toys", "Relecloud", "Datum Corporation", "Graphic Design Institute",
    "Southridge Video", "Margie's Travel", "Lamna Healthcare", "First Up Consultants",
    "Bellows College", "Consolidated Messenger", "Nod Publishers", "Tasmanian Traders",
    "Best For You Organics", "City Power & Light", "Liberty's Delightful Sinful Bakery",
]
INDUSTRY = {
    "Northwind Analytics": "data analytics", "Contoso Health": "healthcare",
    "Fabrikam Systems": "software", "Adventure Works": "retail",
    "Tailspin Labs": "technology", "Wide World Importers": "logistics",
    "Lucerne Financial": "financial services", "Proseware": "software",
    "Litware": "software", "Woodgrove Bank": "banking", "Coho Logistics": "logistics",
    "Fourth Coffee": "food and beverage", "Alpine Ski House": "hospitality",
    "Blue Yonder Airlines": "travel", "Humongous Insurance": "insurance",
    "Trey Research": "research", "VanArsdel": "manufacturing", "Wingtip Toys": "retail",
    "Relecloud": "cloud services", "Datum Corporation": "data services",
    "Graphic Design Institute": "education", "Southridge Video": "media",
    "Margie's Travel": "travel", "Lamna Healthcare": "healthcare",
    "First Up Consultants": "consulting", "Bellows College": "education",
    "Consolidated Messenger": "logistics", "Nod Publishers": "publishing",
    "Tasmanian Traders": "retail", "Best For You Organics": "consumer goods",
    "City Power & Light": "energy", "Liberty's Delightful Sinful Bakery": "food and beverage",
}
CITIES = [
    ("New York", "New York", "NY"), ("San Francisco", "California", "CA"),
    ("Seattle", "Washington", "WA"), ("Austin", "Texas", "TX"), ("Chicago", "Illinois", "IL"),
    ("Boston", "Massachusetts", "MA"), ("Atlanta", "Georgia", "GA"), ("Denver", "Colorado", "CO"),
    ("Dallas", "Texas", "TX"), ("Los Angeles", "California", "CA"),
    ("Washington", "District of Columbia", "DC"), ("Raleigh", "North Carolina", "NC"),
    ("Phoenix", "Arizona", "AZ"), ("Minneapolis", "Minnesota", "MN"),
    ("Philadelphia", "Pennsylvania", "PA"), ("Miami", "Florida", "FL"),
    ("Pittsburgh", "Pennsylvania", "PA"), ("Columbus", "Ohio", "OH"),
    ("Portland", "Oregon", "OR"), ("Salt Lake City", "Utah", "UT"),
]

# role -> (title id, weight, core skills, extra skills)
ROLES = {
    "Data Analyst": ("data-analyst", 9, ["sql", "excel", "tableau", "data-analysis", "data-visualization"],
                     ["python", "power-bi", "statistics", "r", "looker", "ab-testing", "communication", "attention-to-detail"]),
    "Data Scientist": ("data-scientist", 7, ["python", "machine-learning", "statistics", "sql"],
                       ["deep-learning", "tensorflow", "pytorch", "scikit-learn", "pandas", "nlp", "spark", "ab-testing", "aws", "r", "communication"]),
    "Data Engineer": ("data-engineer", 6, ["sql", "python", "etl", "spark"],
                      ["airflow", "kafka", "snowflake", "dbt", "aws", "data-modeling", "data-warehousing", "databricks", "docker", "scala"]),
    "Machine Learning Engineer": ("machine-learning-engineer", 3, ["python", "machine-learning", "deep-learning"],
                                  ["pytorch", "tensorflow", "mlops", "docker", "kubernetes", "aws", "generative-ai", "nlp", "spark"]),
    "Software Engineer": ("software-engineer", 10, ["java", "python", "git"],
                          ["javascript", "go", "cpp", "csharp", "docker", "kubernetes", "aws", "rest-api", "microservices", "ci-cd", "system-design", "unit-testing", "agile", "sql"]),
    "Front-End Developer": ("frontend-developer", 4, ["javascript", "react", "html", "css"],
                            ["typescript", "vue", "angular", "git", "rest-api", "ux-design", "unit-testing", "agile"]),
    "Backend Developer": ("backend-developer", 4, ["java", "python", "sql", "rest-api"],
                          ["nodejs", "postgresql", "docker", "kubernetes", "aws", "microservices", "kafka", "go", "dotnet", "csharp", "redis"]),
    "Full Stack Developer": ("full-stack-developer", 3, ["javascript", "react", "nodejs", "sql"],
                             ["typescript", "python", "mongodb", "aws", "docker", "git", "rest-api", "graphql"]),
    "DevOps Engineer": ("devops-engineer", 4, ["aws", "kubernetes", "docker", "ci-cd"],
                        ["terraform", "linux", "jenkins", "ansible", "python", "bash", "azure", "git", "gcp"]),
    "Cloud Engineer": ("cloud-engineer", 2, ["aws", "azure", "cloud-computing"],
                       ["terraform", "kubernetes", "docker", "linux", "networking", "python", "gcp"]),
    "Product Manager": ("product-manager", 4, ["product-management", "agile", "stakeholder-management"],
                        ["jira", "data-analysis", "ab-testing", "sql", "ux-design", "leadership", "communication"]),
    "Project Manager": ("project-manager", 6, ["project-management", "stakeholder-management", "communication"],
                        ["agile", "scrum", "budgeting", "risk-management", "jira", "microsoft-office", "leadership", "change-management"]),
    "Business Analyst": ("business-analyst", 5, ["business-analysis", "sql", "excel"],
                         ["tableau", "power-bi", "stakeholder-management", "agile", "process-improvement", "jira", "communication"]),
    "Financial Analyst": ("financial-analyst", 4, ["financial-analysis", "excel", "forecasting"],
                          ["budgeting", "accounting", "sql", "powerpoint", "sap", "power-bi", "attention-to-detail"]),
    "Accountant": ("accountant", 3, ["accounting", "excel"],
                   ["quickbooks", "erp", "sap", "budgeting", "compliance", "attention-to-detail"]),
    "Marketing Manager": ("marketing-manager", 3, ["digital-marketing", "content-marketing"],
                          ["seo", "google-analytics", "hubspot", "market-research", "salesforce", "leadership", "creativity"]),
    "Marketing Specialist": ("marketing-specialist", 3, ["digital-marketing", "seo"],
                             ["content-marketing", "google-analytics", "hubspot", "adobe-creative-suite", "creativity", "communication"]),
    "Sales Representative": ("sales-representative", 4, ["sales", "crm"],
                             ["salesforce", "negotiation", "customer-focus", "account-management", "time-management", "communication"]),
    "Customer Service Representative": ("customer-service-representative", 3, ["customer-service", "communication"],
                                        ["problem-solving", "crm", "microsoft-office", "time-management", "adaptability"]),
    "UX Designer": ("ux-designer", 2, ["ux-design", "figma"],
                    ["adobe-creative-suite", "html", "css", "agile", "communication", "creativity"]),
    "Security Analyst": ("security-analyst", 2, ["cybersecurity", "network-security"],
                         ["linux", "python", "compliance", "risk-management", "networking", "aws"]),
    "Registered Nurse": ("registered-nurse", 3, ["patient-care", "electronic-health-records"],
                         ["hipaa", "communication", "teamwork", "critical-thinking", "attention-to-detail"]),
    "HR Specialist": ("hr-specialist", 2, ["recruiting", "interpersonal-skills"],
                      ["microsoft-office", "compliance", "organizational-skills", "communication"]),
}
SENIORITY = [("", 5, "Mid-Senior level"), ("Senior ", 3, "Mid-Senior level"), ("Junior ", 1, "Entry level"),
             ("Lead ", 1, "Mid-Senior level"), ("Associate ", 1, "Associate")]
SOFT = ["communication", "problem-solving", "teamwork", "leadership", "attention-to-detail",
        "time-management", "critical-thinking", "presentation-skills", "mentoring", "adaptability"]
# skills written in lower case inside sentences
COMMON = {"statistics", "data-analysis", "data-visualization", "data-modeling", "data-warehousing",
          "data-governance", "data-quality", "big-data", "business-intelligence", "machine-learning",
          "deep-learning", "computer-vision", "cloud-computing", "networking", "cybersecurity",
          "network-security", "software-development", "unit-testing", "system-design",
          "project-management", "product-management", "program-management", "stakeholder-management",
          "change-management", "risk-management", "budgeting", "financial-analysis", "forecasting",
          "accounting", "business-analysis", "process-improvement", "supply-chain", "digital-marketing",
          "content-marketing", "market-research", "sales", "account-management", "customer-service",
          "technical-writing", "recruiting", "compliance", "patient-care", "electronic-health-records",
          "communication", "leadership", "teamwork", "problem-solving", "critical-thinking",
          "attention-to-detail", "time-management", "presentation-skills", "mentoring", "negotiation",
          "adaptability", "creativity", "customer-focus", "interpersonal-skills", "organizational-skills",
          "microservices", "predictive-modeling", "artificial-intelligence", "generative-ai", "rest-api"}
TEXT_FORM = {"go": "Golang", "bash": "Bash", "excel": "Excel", "r": "R", "rest-api": "REST APIs",
             "ux-design": "UX design", "ab-testing": "A/B testing", "nlp": "natural language processing",
             "generative-ai": "generative AI", "seo": "SEO", "crm": "CRM", "erp": "ERP", "etl": "ETL",
             "sql": "SQL"}
ALIASES = {"machine-learning": "ML", "kubernetes": "K8s", "javascript": "JS", "postgresql": "Postgres",
           "excel": "Microsoft Excel", "nlp": "NLP", "aws": "Amazon Web Services", "power-bi": "PowerBI"}

VERBS = ["Build", "Maintain", "Design", "Improve", "Own", "Plan", "Review", "Support", "Deliver",
         "Automate", "Document", "Scale", "Monitor", "Prototype", "Coordinate", "Evaluate", "Launch"]
OBJECTS = ["reporting workflows", "internal tools", "customer-facing features", "quarterly plans",
           "data products", "process documentation", "team roadmaps", "service integrations",
           "vendor relationships", "training materials", "release schedules", "operational dashboards",
           "client deliverables", "budget proposals", "quality checks", "onboarding guides", "pilot programs"]
WITH = ["using {a}", "with {a} and {b}", "that rely on {a}", "built on {a}", "alongside {a} specialists",
        "for teams that use {a}", "where {a} matters"]
FOR = ["for our {dept} group", "across several business units", "with minimal supervision",
       "in close partnership with engineering", "for regional offices", "on a weekly cadence", ""]
REQ = [
    "{n}+ years of experience with {a} and {b}.",
    "Strong knowledge of {a}.",
    "Proficiency in {a} is required.",
    "Hands-on experience with {a} is a must.",
    "Solid understanding of {a} and {b}.",
    "Minimum of {n} years of professional experience in {a}.",
]
PREF = [
    "Experience with {a} is a plus.",
    "Knowledge of {a} preferred.",
    "Familiarity with {a} is a bonus.",
    "Exposure to {a} is nice to have.",
]
FIELDS = ["Computer Science", "Mathematics", "Business", "Economics", "Engineering", "Information Systems",
          "Finance", "Marketing", "Nursing", "Communications", "Physics", "Design"]
DEGREE = [
    "Bachelor's degree in {f1} or {f2}, or a related field.",
    "Bachelor's degree or equivalent practical experience.",
    "Master's degree preferred but not required.",
]
TONE = [
    "Join a supportive, inclusive team where your work makes a real impact!",
    "We love learning, celebrate wins together and care about your growth.",
    "You will enjoy flexible hours, a friendly culture and great benefits.",
    "This is a fast-paced, high-pressure environment with tight deadlines.",
    "Overtime and weekend work may be required during busy periods.",
    "The role involves handling difficult customer complaints and stressful escalations.",
    "We offer a stable role with clear processes.",
    "Turnover is high and the workload can be overwhelming at times.",
    "Expect frequent travel, on-call rotations and occasional conflict with demanding clients.",
    "You will thrive in a warm, collaborative and welcoming culture.",
]
HARSH = [
    "Missed deadlines will not be tolerated.",
    "This job is stressful, repetitive and physically demanding.",
    "Poor performers will be terminated without warning.",
    "Complaints about long hours will be ignored.",
    "Expect angry customers, constant pressure and frequent criticism.",
]
BENEFITS = [
    "We offer a competitive salary, health insurance, 401(k) matching and paid time off.",
    "Benefits include medical, dental and vision insurance, paid parental leave and a learning budget.",
    "This position offers a hybrid schedule, an annual bonus and tuition reimbursement.",
    "We offer remote-friendly work, wellness stipends and generous paid time off.",
]
EEO = ("{c} is an equal opportunity employer. All qualified applicants will receive consideration "
       "for employment without regard to race, color, religion, sex, sexual orientation, gender "
       "identity, national origin, disability or veteran status.")


def text_form(sid: str, meta: dict, rng: random.Random) -> str:
    """How a skill is written inside a sentence (sometimes an alias)."""
    if sid in ALIASES and rng.random() < 0.25:
        return ALIASES[sid]
    if sid in TEXT_FORM:
        return TEXT_FORM[sid]
    name = meta[sid]["name"]
    return name.lower() if sid in COMMON else name


def pick_skills(core: list[str], extra: list[str], rng: random.Random) -> list[str]:
    k_core = rng.randint(max(1, len(core) - 2), len(core))
    chosen = rng.sample(core, k_core) + rng.sample(extra, rng.randint(2, min(6, len(extra))))
    return list(dict.fromkeys(chosen))


def bullets(lines: list[str], use_html: bool) -> str:
    if use_html:
        return "<ul>" + "".join(f"<li>{x}</li>" for x in lines) + "</ul>"
    return "\n".join(f"• {x}" for x in lines)


def compose(rng: random.Random, meta: dict, role: str, info: tuple, seniority: str) -> dict:
    tid, _, core, extra = info
    company = rng.choice(COMPANIES)
    city, state, abbr = rng.choice(CITIES)
    remote = rng.random() < 0.2
    skills = pick_skills(core, extra, rng)
    rng.shuffle(skills)
    n_pref = max(1, len(skills) // 3)
    req, pref = skills[:-n_pref], skills[-n_pref:]
    f = lambda s: text_form(s, meta, rng)
    title = f"{seniority}{role}"
    where = rng.choice([f"{city}, {state}", f"{city}, {abbr}", city])
    intro = rng.choice([
        f"{company} is a {INDUSTRY[company]} company headquartered in {where}.",
        f"About us: {company} serves customers across the country in {INDUSTRY[company]}.",
        f"At {company}, we build {INDUSTRY[company]} products for millions of users.",
        f"Founded two decades ago, {company} is a growing name in {INDUSTRY[company]}.",
    ])
    hire = rng.choice([
        f"We are looking for a {title} to join our team in {city}.",
        f"{company} is hiring a {title} in {where}.",
        f"As a {title}, you will work with teams in {where} and across the country.",
    ])
    if remote:
        hire += " This role can be performed remotely from anywhere in the United States."
    use_html = rng.random() < 0.4
    pairs = lambda pool: (pool[i % len(pool)] for i in range(len(pool)))
    req_cycle = list(pairs(req or skills))
    do_lines = []
    for _ in range(4):
        tail = "" if rng.random() < 0.8 else rng.choice(FOR).format(dept=rng.choice(["analytics", "engineering", "operations", "product", "finance"]))
        line = f"{rng.choice(VERBS)} {rng.choice(OBJECTS)} {rng.choice(WITH)}" + (f" {tail}" if tail else "")
        do_lines.append(line.format(a=f(rng.choice(skills)), b=f(rng.choice(skills))) + ".")
    req_lines = []
    for i, t in enumerate(rng.sample(REQ, min(len(REQ), max(2, len(req_cycle))))):
        a = req_cycle[i % len(req_cycle)]
        b = req_cycle[(i + 1) % len(req_cycle)]
        req_lines.append(t.format(a=f(a), b=f(b), n=rng.choice([2, 3, 4, 5])))
    soft = rng.sample(SOFT, 2)
    req_lines.append(f"Excellent {f(soft[0])} and {f(soft[1])} skills.")
    f1, f2 = rng.sample(FIELDS, 2)
    req_lines.append(rng.choice(DEGREE).format(f1=f1, f2=f2))
    pref_lines = [rng.choice(PREF).format(a=f(s)) for s in pref]
    tone = rng.sample(HARSH, 3) if rng.random() < 0.12 else [rng.choice(TONE)]
    parts = [intro, hire, *tone, "What you will do:", bullets(do_lines, use_html),
             "What you bring:", bullets(req_lines, use_html), "Nice to have:", bullets(pref_lines, use_html),
             rng.choice(BENEFITS)]
    if rng.random() < 0.3:
        parts.append(rng.choice(TONE))
    if rng.random() < 0.15:
        parts.append(f"Questions? Email careers@{company.split()[0].lower()}.example.com or call 555-010-{rng.randint(1000, 9999)}.")
    parts.append(EEO.format(c=company))
    joiner = "" if use_html else "\n"
    desc = joiner.join(f"<p>{p}</p>" if use_html and not p.startswith("<ul>") else p for p in parts)
    return {
        "title": title, "company_name": company,
        "location": "United States" if remote and rng.random() < 0.5 else f"{city}, {abbr}",
        "description": desc,
        "skills_desc": ", ".join(meta[s]["name"] for s in skills) if rng.random() < 0.3 else "",
        "formatted_work_type": rng.choices(["Full-time", "Contract", "Part-time"], [8, 2, 1])[0],
        "remote_allowed": 1.0 if remote else None,
    }


def make(n: int, seed: int) -> pd.DataFrame:
    rng = random.Random(seed)
    meta = json.loads((ROOT / "patterns" / "skill_meta.json").read_text(encoding="utf-8"))["skills"]
    roles = list(ROLES)
    weights = [ROLES[r][1] for r in roles]
    rows = []
    for i in range(n):
        role = rng.choices(roles, weights)[0]
        sen, _, level = rng.choices(SENIORITY, [s[1] for s in SENIORITY])[0]
        row = compose(rng, meta, role, ROLES[role], sen)
        row["job_id"] = 900000000 + i
        row["formatted_experience_level"] = level
        row["listed_time"] = 1704067200000 + rng.randint(0, 365) * 86400000  # days in 2024 (ms)
        rows.append(row)
    cols = ["job_id", "title", "company_name", "location", "description", "skills_desc",
            "formatted_experience_level", "formatted_work_type", "remote_allowed", "listed_time"]
    return pd.DataFrame(rows)[cols]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    df = make(args.n, args.seed)
    out = ROOT / "data" / "postings_sample.csv.gz"
    df.to_csv(out, index=False, compression={"method": "gzip", "mtime": 0})
    info = {
        "kind": "synthetic-demo",
        "label": "Synthetic demo data (fictional postings)",
        "generator": "scripts/make_demo_sample.py",
        "seed": args.seed,
        "n_rows": len(df),
        "note": ("Fictional job postings composed from templates for development and demo. "
                 "Not the Kaggle dataset. Replace with scripts/make_sample.py output for real results."),
    }
    (ROOT / "data" / "sample_info.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}: {len(df)} rows, {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
