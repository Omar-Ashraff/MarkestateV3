export const agents = [
  {
    id: 1,
    name: "Orchestrator Agent",
    role: "Central Brain",
    icon: "◈",
    color: "#7B1535",
    desc: "Routes tasks between all specialized agents. Ensures coherent output and an integrated final strategy delivered to the dashboard.",
    outputs: ["Integrated marketing strategy", "Scenario comparison reports", "Agent task routing"],
  },
  {
    id: 2,
    name: "Clustering Agent",
    role: "Unit Grouping",
    icon: "⬡",
    color: "#5A3E2B",
    desc: "Applies unsupervised ML (K-Means + Davies-Bouldin) to group real estate units into meaningful market segments automatically.",
    outputs: ["Unit cluster assignments", "Silhouette quality scores", "Segment feature profiles"],
  },
  {
    id: 3,
    name: "Persona Agent",
    role: "Buyer Profiling",
    icon: "◎",
    color: "#8B6914",
    desc: "Uses LLM reasoning to match each cluster to an ideal buyer persona: Young Professionals, Growing Families, Investors, or Luxury Buyers.",
    outputs: ["Persona cards per cluster", "Budget sensitivity models", "Awareness-to-conversion predictions"],
  },
  {
    id: 4,
    name: "Research Agent",
    role: "Market Intelligence",
    icon: "◉",
    color: "#2B4A3A",
    desc: "RAG-powered agent that retrieves grounded demand analysis, competitor benchmarking, and optimal channel recommendations per persona.",
    outputs: ["Market demand reports", "Competitor pricing insights", "Channel performance rankings"],
  },
  {
    id: 5,
    name: "Strategy Agent",
    role: "Channel Optimization",
    icon: "◆",
    color: "#1A3A5C",
    desc: "Selects optimal marketing channels per persona. Young Professionals → Instagram/LinkedIn; Families → Facebook/Google Ads; Luxury → influencer partnerships.",
    outputs: ["Channel allocation mix", "Messaging angle framework", "Budget distribution matrix"],
  },
  {
    id: 6,
    name: "Planning Agent",
    role: "Campaign Scheduling",
    icon: "▣",
    color: "#4A1A5C",
    desc: "Builds week-by-week campaign schedules. Determines which units to advertise first based on demand, margin, and persona fit for maximum conversion.",
    outputs: ["4–12 week campaign roadmap", "Unit priority rankings", "Launch timing calendar"],
  },
  {
    id: 7,
    name: "Content Agent",
    role: "Creative Production",
    icon: "◐",
    color: "#3D4A1A",
    desc: "Generates ready-to-use creative assets. Facebook ad copy (100 words), Instagram captions (50 words + hashtags), and 30-second video scripts.",
    outputs: ["Facebook ad copy", "Instagram captions + hashtags", "30-second video scripts"],
  },
  {
    id: 8,
    name: "Analytics Agent",
    role: "Performance Metrics",
    icon: "◑",
    color: "#1A4A4A",
    desc: "Projects revenue forecasts, ROI, conversion rates, and CPA. Compares Baseline vs Optimized AI coordination scenarios with sensitivity analysis.",
    outputs: ["Revenue forecast models", "ROI & CPA projections", "Baseline vs. Optimized comparison"],
  },
];

export const pipeline = [
  {
    layer: "01",
    title: "Data Engineering & Ingestion",
    desc: "Real estate unit datasets, competitor pricing databases, market demand indicators, and historical campaign data — cleaned, validated, feature-extracted, and normalized into a structured output format.",
    icon: "⬆",
    tech: ["Data Cleaning & Validation", "Feature Extraction", "Normalization", "Structured Output"],
  },
  {
    layer: "02",
    title: "ML Clustering & Persona Generation",
    desc: "Unsupervised machine learning groups units by price, area, view type, location, and delivery date into buyer-ready segments. LLMs then reason over each cluster to generate rich buyer personas.",
    icon: "⬡",
    tech: ["K-Means Clustering", "Silhouette Scoring", "LLM Persona Generation", "Davies-Bouldin Index"],
  },
  {
    layer: "03",
    title: "Market Intelligence (RAG)",
    desc: "Retrieval-augmented generation pulls grounded market research to contextualize each cluster within the Cairo and North Coast real estate markets. Competitor benchmarking and channel rankings are produced per persona.",
    icon: "◎",
    tech: ["RAG Pipeline", "Competitor Benchmarking", "Demand Analysis", "Source-Cited Outputs"],
  },
  {
    layer: "04",
    title: "Campaign Planning & Automation",
    desc: "The Planning and Content agents collaborate to build a fully automated weekly campaign plan — with unit prioritization, persona-channel matching, ad copy generation, and scheduling output to the UI dashboard.",
    icon: "▣",
    tech: ["Unit Prioritization", "Weekly Scheduling", "Ad Copy Generation", "UI Dashboard Output"],
  },
];

export const navItems = ["Overview", "Pipeline", "Agents", "Demo", "Metrics"];

export const teamMembers = ["Mohamed El-Sayed", "Salma Tawfik", "Youssef Aboelezz", "Omar Ashraf"];

export const demoSteps = [
  { label: "Upload Dataset", detail: "Loading 1,200 real estate units from Cairo & North Coast...", icon: "⬆" },
  { label: "Ingestion Agent", detail: "Cleaning, validating, normalizing unit features across 12 columns...", icon: "◈" },
  { label: "Clustering Agent", detail: "Running K-Means → 4 clusters detected (Silhouette Score: 0.67)", icon: "⬡" },
  { label: "Persona Agent", detail: "LLM matched: Luxury Buyers · Young Professionals · Investors · Families", icon: "◎" },
  { label: "Research Agent", detail: "RAG retrieved: North Coast demand +18% YoY · Instagram #1 for Luxury segment", icon: "◉" },
  { label: "Strategy + Content", detail: "8-week plan generated · 48 ad copies written · 4 video scripts produced ✓", icon: "▣" },
];

export const demoResults = [
  { label: "Clusters Found", val: "4", color: "#7B1535" },
  { label: "Personas Matched", val: "4", color: "#8B6914" },
  { label: "Units Prioritized", val: "1,200", color: "#1A3A5C" },
  { label: "Campaign Weeks", val: "8", color: "#2B4A3A" },
  { label: "Ad Copies Generated", val: "48", color: "#4A1A5C" },
  { label: "Est. Conversion Lift", val: "+34%", color: "#1A4A4A" },
];

export const risks = [
  { risk: "LLM Hallucination", mit: "RAG with source citation ensures all market claims are grounded in retrieved documents." },
  { risk: "Weak Clustering", mit: "Multiple algorithms tested (K-Means, DBSCAN) with expert domain tuning per iteration." },
  { risk: "API Cost Overruns", mit: "Response caching, batch processing pipelines, and open-source model fallbacks." },
];
