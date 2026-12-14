/* ────────────────────────────────────────────────────────────────
   Resume data for /resume.
   Public page: keep employer-internal details (codenames, row
   counts, internal metrics) out of this file.
──────────────────────────────────────────────────────────────── */

export type SkillCategory =
  | "AI & Agents"
  | "ML & Statistics"
  | "Data & Cloud"
  | "BI & Analytics"
  | "Development"
  | "MarTech";

export interface Skill {
  name:     string;
  category: SkillCategory;
}

export interface ExperienceItem {
  id:         string;
  company:    string;
  role:       string;
  period:     string;
  context:    string;
  summary:    string;
  highlights: string[];
  skills:     string[];
  current?:   boolean;
}

export interface ProjectItem {
  title:   string;
  eyebrow: string;
  summary: string;
  href:    string;
  skills:  string[];
}

export interface Certification {
  title:   string;
  issuer:  string;
  date:    string;
  verify?: string;
}

/** Set to false to hide the independent-consulting entry from the public page. */
export const SHOW_CONSULTING = true;

export const PROFILE = {
  name:     "Joshua Sánchez",
  headline: "Data Science & Applied AI",
  role:     "Senior Data Analyst",
  location: "Mexico City",
  email:    "joshuaisan17o@gmail.com",
  linkedin: "https://www.linkedin.com/in/joshua-ismael-s%C3%A1nchez-reyes-903abb270/?skipRedirect=true",
  github:   "https://github.com/shua1is10",
  summary:
    "I turn marketing, sales and business data into decisions. I build forecasting and machine learning models that run in production, AI agents connected to company data through APIs and MCP, and full-stack analytics apps that use LLMs to recommend the next action. Engineering degrees in Data Science and Mathematics, plus MIT coursework in machine learning, probability and causal time series.",
};

export const STATS = [
  { value: "3+",  label: "years in data & analytics" },
  { value: "5",   label: "LATAM countries forecasted" },
  { value: "10+", label: "AI agents & automations built" },
  { value: "3",   label: "MIT Open Learning certificates" },
];

export const SKILL_CATEGORIES: SkillCategory[] = [
  "AI & Agents", "ML & Statistics", "Data & Cloud", "BI & Analytics", "Development", "MarTech",
];

export const SKILLS: Skill[] = [
  { name: "LLMs (Claude, GPT, Gemini)", category: "AI & Agents" },
  { name: "AI Agents",                  category: "AI & Agents" },
  { name: "MCP",                        category: "AI & Agents" },
  { name: "Conversational AI",          category: "AI & Agents" },
  { name: "Prompt Engineering",         category: "AI & Agents" },
  { name: "n8n",                        category: "AI & Agents" },

  { name: "Forecasting",                category: "ML & Statistics" },
  { name: "Machine Learning",           category: "ML & Statistics" },
  { name: "scikit-learn",               category: "ML & Statistics" },
  { name: "NLP & Sentiment",            category: "ML & Statistics" },
  { name: "Statistical Testing",        category: "ML & Statistics" },
  { name: "Causal Time Series",         category: "ML & Statistics" },
  { name: "PyTorch",                    category: "ML & Statistics" },

  { name: "Python",                     category: "Data & Cloud" },
  { name: "SQL",                        category: "Data & Cloud" },
  { name: "BigQuery",                   category: "Data & Cloud" },
  { name: "ETL Pipelines",              category: "Data & Cloud" },
  { name: "Supabase",                   category: "Data & Cloud" },
  { name: "Docker",                     category: "Data & Cloud" },
  { name: "AWS (S3, Athena)",           category: "Data & Cloud" },
  { name: "Git",                        category: "Data & Cloud" },

  { name: "Power BI",                   category: "BI & Analytics" },
  { name: "Looker Studio",              category: "BI & Analytics" },
  { name: "Tableau",                    category: "BI & Analytics" },
  { name: "Excel & VBA",                category: "BI & Analytics" },
  { name: "Attribution & Funnels",      category: "BI & Analytics" },
  { name: "KPIs & OKRs",                category: "BI & Analytics" },

  { name: "React & Next.js",            category: "Development" },
  { name: "TypeScript & Node.js",       category: "Development" },
  { name: "Google Apps Script",         category: "Development" },
  { name: "REST APIs",                  category: "Development" },

  { name: "HubSpot CRM",                category: "MarTech" },
  { name: "Paid Media",                 category: "MarTech" },
  { name: "Social Listening",           category: "MarTech" },
];

const EXPERIENCE_ALL: ExperienceItem[] = [
  {
    id:      "buk",
    company: "Buk",
    role:    "Business Operations Analyst · Marketing",
    period:  "Apr 2026 — Present",
    context: "HR Tech · Mexico & LATAM",
    current: true,
    summary:
      "Data, forecasting and AI automation for the Marketing team across Mexico and LATAM, working alongside the Head of Marketing.",
    highlights: [
      "Built a machine learning forecasting engine (regularized Ridge and CART, leakage-safe validation, automated tests) that projects weekly and monthly commercial opportunities across 5 LATAM countries with ~90% accuracy.",
      "Shipped its full-stack dashboard (React, TypeScript, Node.js, Docker, BigQuery) with tactical recommendations generated by the Gemini API, used by Marketing and Sales leadership.",
      "Deployed a conversational AI lead funnel (Vambe + HubSpot) that captured, qualified and scheduled 425 prospects with no human intervention before the sales call.",
      "Built custom agent skills and MCP servers that connect AI agents to BigQuery, Google Workspace and sales-call data, plus a conversation-intelligence pipeline for SDR coaching.",
      "Ran paid media lead-quality and attribution analyses in BigQuery that kept the top pipeline-driving campaigns running and focused optimization on wasted spend.",
      "Automated operations with Google Apps Script: round-robin sales booking (Calendar & Meet) and a central marketing calendar for 8 teams.",
      "Co-manage marketing operations and the paid media budget (Google, Meta, TikTok Ads) with the Head of Marketing, contributing to +147% commercial opportunities (Jan–Nov).",
    ],
    skills: [
      "Forecasting", "Machine Learning", "scikit-learn", "Python", "SQL", "BigQuery", "Docker", "Git",
      "React & Next.js", "TypeScript & Node.js", "LLMs (Claude, GPT, Gemini)", "AI Agents", "MCP",
      "Conversational AI", "Prompt Engineering", "Google Apps Script", "REST APIs", "HubSpot CRM",
      "Paid Media", "Attribution & Funnels", "KPIs & OKRs", "Power BI", "Looker Studio",
    ],
  },
  {
    id:      "facto",
    company: "FACTO",
    role:    "Founder & Lead Data Solutions Architect",
    period:  "Jan 2026 — Present",
    context: "Independent data & AI consultancy",
    current: true,
    summary:
      "Boutique consultancy delivering data and AI solutions for companies and SMBs in 5-week implementation cycles.",
    highlights: [
      "Dynamic pricing: time-series forecasting models and an interactive pricing simulator, delivered to clients in telecom and food & beverage.",
      "Multi-agent content system on n8n with the Claude API, Canva and Adobe Firefly, with human approval in Slack, running in production.",
      "WhatsApp conversational agents (ManyChat, n8n, Claude/OpenAI) feeding Supabase ETL pipelines and executive dashboards for SMBs.",
      "Full-stack platforms with Next.js and Supabase (role-based access, automated Excel and PDF reporting).",
    ],
    skills: [
      "Forecasting", "AI Agents", "LLMs (Claude, GPT, Gemini)", "n8n", "Conversational AI",
      "Prompt Engineering", "Supabase", "ETL Pipelines", "React & Next.js", "REST APIs",
      "Looker Studio", "Power BI", "Python",
    ],
  },
  {
    id:      "ganem",
    company: "Ganem México",
    role:    "Senior Data Analyst",
    period:  "Feb 2024 — Apr 2026",
    context: "Marketing & media · Samsung, Honda, Comex",
    summary:
      "Campaign, social and media analytics for enterprise brands in consumer electronics, automotive and paints.",
    highlights: [
      "Built an LLM-powered social listening agent that ingests mentions, classifies sentiment and surfaces emerging topics with actionable summaries.",
      "Developed Gridspiration for Comex: a Python app on the Meta API that extracts color palettes from Instagram feeds and recommends shades from the catalog.",
      "Analyzed launches and campaigns for Samsung (Galaxy S24, S25, Z Flip6, Z Fold6), Comex (Color of the Year 2024–2025) and Honda (media investment vs. units sold by region), with monthly competitive benchmarks.",
      "Automated ETL and reporting with Python and Excel VBA, and built dashboards in Power BI, Looker Studio and Tableau that reduced manual errors.",
    ],
    skills: [
      "LLMs (Claude, GPT, Gemini)", "AI Agents", "NLP & Sentiment", "Social Listening", "Python",
      "REST APIs", "SQL", "ETL Pipelines", "Excel & VBA", "Power BI", "Looker Studio", "Tableau",
      "Paid Media", "Attribution & Funnels",
    ],
  },
  {
    id:      "genio",
    company: "Genio Inventivo",
    role:    "Junior Data Scientist",
    period:  "Jul 2023 — Jan 2024",
    context: "Lending",
    summary: "Data science for credit decisions.",
    highlights: [
      "Wrote complex SQL to analyze and approve credit applications against business policies.",
      "Automated OCR extraction of scanned documents into structured, system-ready data.",
      "Supported the development of predictive risk models.",
    ],
    skills: ["SQL", "Python", "Machine Learning", "ETL Pipelines"],
  },
];

export const EXPERIENCE = EXPERIENCE_ALL.filter((e) => SHOW_CONSULTING || e.id !== "facto");

export const PROJECTS: ProjectItem[] = [
  {
    title:   "YouTube Topic Intelligence",
    eyebrow: "Data engineering · NLP",
    summary:
      "Production-style ETL on the YouTube Data API with data quality gates, VADER sentiment and FDR-corrected statistics, plus an AWS lakehouse extension.",
    href:    "/projects/youtube-topic-intelligence",
    skills:  ["Python", "ETL Pipelines", "NLP & Sentiment", "Statistical Testing", "AWS (S3, Athena)", "React & Next.js"],
  },
  {
    title:   "International Football Predictive Engine",
    eyebrow: "Machine learning · LLMs",
    summary:
      "Scraping, ETL and multinomial logistic regression with a live tracking system and 72 LLM-generated match reports.",
    href:    "/projects/football-predictive-engine",
    skills:  ["Python", "Machine Learning", "scikit-learn", "LLMs (Claude, GPT, Gemini)", "React & Next.js"],
  },
  {
    title:   "Dynamic Pricing Dashboard",
    eyebrow: "Forecasting",
    summary: "Time-series forecasting that turns market signals into pricing intelligence.",
    href:    "/projects/dynamic-pricing",
    skills:  ["Forecasting", "Python", "React & Next.js"],
  },
  {
    title:   "Web Analytics & Behavior Dashboard",
    eyebrow: "Product analytics",
    summary: "Full-funnel view of sessions, bounce rate, traffic sources and conversion paths.",
    href:    "/projects/web-analytics",
    skills:  ["Attribution & Funnels", "KPIs & OKRs", "React & Next.js"],
  },
];

export const EDUCATION = [
  { school: "Universidad Tecnológica de México (UNITEC)", degree: "B.Eng. in Data Science",            date: "2025" },
  { school: "Instituto Politécnico Nacional (IPN)",        degree: "B.Eng. in Mathematical Engineering", date: "2022" },
  { school: "MITx · Massachusetts Institute of Technology", degree: "MicroMasters in Statistics and Data Science", date: "In progress" },
];

export const CERTIFICATIONS: Certification[] = [
  {
    title:  "Machine Learning with Python: from Linear Models to Deep Learning",
    issuer: "MIT Open Learning",
    date:   "Aug 2026",
    verify: "https://learn.mit.edu/certificate/course/bf93a161-f9e6-40f4-8c60-97d28002b2e1",
  },
  {
    title:  "Learning Time Series with Interventions",
    issuer: "MIT Open Learning",
    date:   "Apr 2026",
    verify: "https://learn.mit.edu/certificate/course/246c9077-b373-4d6f-8f71-6e97e9698232",
  },
  {
    title:  "Probability – The Science of Uncertainty and Data",
    issuer: "MIT Open Learning",
    date:   "Apr 2026",
    verify: "https://learn.mit.edu/certificate/course/cfa676b4-775c-403e-8ec7-705a16113342",
  },
  { title: "Inbound Marketing", issuer: "HubSpot Academy", date: "Jun 2026" },
  { title: "Marketing Hub",     issuer: "HubSpot Academy", date: "Jun 2026" },
];

export const SPEAKING = [
  {
    event: "URREATECHday 2026",
    title: "Working better: AI as your co-worker",
    note:  "Talk on practical AI and workflow automation use cases for business teams.",
  },
];
