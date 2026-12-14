"""Landing Page for Personal AI Job Hunter (Blue & White Enterprise SaaS)."""

import html
import streamlit as st
from ui.icons import svg_icon
from ui.styles import render_html


SOURCE_CATALOG = [
    ("linkedin", "LinkedIn", "Job Portal", "Public guest job search across target roles and hubs.", "globe"),
    ("indeed", "Indeed", "Job Portal", "Regional search across India, UAE, Saudi Arabia, and Remote.", "search"),
    ("bayt", "Bayt", "Regional Portal", "Middle East & Gulf technology job listings.", "building"),
    ("gulftalent", "GulfTalent", "Regional Portal", "Curated Gulf & MENA technical opportunities.", "building"),
    ("naukrigulf", "NaukriGulf", "Regional Portal", "UAE & Saudi Arabia engineering postings.", "building"),
    ("greenhouse", "Greenhouse", "Company ATS", "Direct career boards (Anthropic, Databricks, Scale AI, Careem, etc.).", "layers"),
    ("ashby", "Ashby", "Company ATS", "Direct startup & AI lab boards (OpenAI, Cohere, Perplexity, Cursor).", "layers"),
    ("lever", "Lever", "Company ATS", "Direct company postings (Kore.ai, Uniphore).", "layers"),
    ("himalayas", "Himalayas", "Remote Network", "Verified remote-first engineering opportunities.", "globe"),
    ("jobicy", "Jobicy", "Remote Network", "Curated remote tech and AI postings.", "globe"),
    ("weworkremotely", "WeWorkRemotely", "Remote Network", "Global remote programming and ML roles.", "globe"),
    ("remotive", "Remotive", "Remote Network", "Public API feed of remote software & AI roles.", "globe"),
    ("arbeitnow", "Arbeitnow", "Job Board", "European & remote tech opportunities.", "briefcase"),
    ("remoteok", "RemoteOK", "Remote Network", "Public remote engineering & data postings.", "globe"),
    ("serpapi_google_jobs", "Google Jobs (SerpAPI)", "Search API", "Optional Google Jobs discovery (requires SERPAPI_API_KEY).", "search"),
    ("adzuna", "Adzuna", "Search API", "Optional multi-country job API (requires ADZUNA_APP_ID/KEY).", "search"),
]


def _go_workspace(tab: str = "Find Jobs") -> None:
    st.session_state["app_view"] = "workspace"
    st.session_state["workspace_tab"] = tab


def render_navbar() -> None:
    nav_left, nav_right = st.columns([2.2, 3.8])
    with nav_left:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:10px;padding:6px 0;">
              {svg_icon("logo", size=30)}
              <span style="font-weight:700;font-size:1.05rem;color:#0F172A;letter-spacing:-0.01em;">
                Personal AI Job Hunter
              </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with nav_right:
        c1, c2, c3, c4, c5, c6 = st.columns([0.8, 1.2, 0.9, 1.1, 1.1, 1.3])
        with c1:
            st.markdown('<a href="#top-home" style="display:block;padding:8px 0;text-align:center;font-size:0.85rem;font-weight:500;color:#475569;text-decoration:none;">Home</a>', unsafe_allow_html=True)
        with c2:
            st.markdown('<a href="#how-it-works" style="display:block;padding:8px 0;text-align:center;font-size:0.85rem;font-weight:500;color:#475569;text-decoration:none;">How It Works</a>', unsafe_allow_html=True)
        with c3:
            st.markdown('<a href="#features" style="display:block;padding:8px 0;text-align:center;font-size:0.85rem;font-weight:500;color:#475569;text-decoration:none;">Features</a>', unsafe_allow_html=True)
        with c4:
            st.markdown('<a href="#job-sources" style="display:block;padding:8px 0;text-align:center;font-size:0.85rem;font-weight:500;color:#475569;text-decoration:none;">Job Sources</a>', unsafe_allow_html=True)
        with c5:
            if st.button("Workspace", key="nav_workspace", use_container_width=True):
                _go_workspace("Overview")
                st.rerun()
        with c6:
            if st.button("Get Started", key="nav_get_started", type="primary", use_container_width=True):
                _go_workspace("Find Jobs")
                st.rerun()

    st.markdown('<hr style="margin:0.25rem 0 1.75rem 0;border:none;border-top:1px solid #E2E8F0;">', unsafe_allow_html=True)


def render_hero() -> None:
    st.markdown('<div id="top-home"></div>', unsafe_allow_html=True)
    left, right = st.columns([1.15, 1.0], gap="large")

    with left:
        st.markdown(
            f"""
            <div class="hero-kicker">
              {svg_icon("sparkles", size=14, color="#2563EB")}
              <span>AI-POWERED CAREER DISCOVERY</span>
            </div>
            <h1 class="hero-h1">Stop Searching for Jobs. Start Finding the Right Opportunities.</h1>
            <p class="hero-desc">
              Your personal AI job-hunting assistant. Upload your resume, choose your preferred roles and locations,
              and let AI discover relevant opportunities across job portals and company career pages.
            </p>
            """,
            unsafe_allow_html=True,
        )

        cta1, cta2, _ = st.columns([1.3, 1.35, 0.7])
        with cta1:
            if st.button("Find My Next Job", key="hero_primary_cta", type="primary", use_container_width=True):
                _go_workspace("Find Jobs")
                st.rerun()
        with cta2:
            st.markdown(
                '<a href="#how-it-works" style="display:inline-flex;align-items:center;justify-content:center;'
                'width:100%;padding:0.55rem 1rem;border-radius:8px;background:#FFFFFF;color:#0F172A;'
                'border:1px solid #E2E8F0;font-weight:600;font-size:0.875rem;text-decoration:none;">'
                'Explore How It Works</a>',
                unsafe_allow_html=True,
            )

        st.markdown(
            '<div class="hero-subnote">Smarter job discovery. Better matches. Less manual searching.</div>',
            unsafe_allow_html=True,
        )

    with right:
        # Realistic Product Interface Mockup (explicitly labeled as Illustrative Product Preview)
        render_html(
            f"""
            <div class="mockup-shell">
              <div class="mockup-topbar">
                <div style="display:flex;align-items:center;gap:6px;">
                  {svg_icon("activity", size=14, color="#2563EB")}
                  <span>Personal AI Job Hunter — Workspace</span>
                </div>
                <span style="background:#EFF6FF;color:#2563EB;border:1px solid #BFDBFE;padding:2px 8px;border-radius:9999px;font-size:0.7rem;">
                  Illustrative Product Preview
                </span>
              </div>
              <div class="mockup-body">
                <div class="mockup-status-row">
                  <span class="mockup-chip mockup-chip-success">
                    {svg_icon("check-circle", size=13, color="#16A34A")} Resume uploaded successfully
                  </span>
                  <span class="mockup-chip">
                    {svg_icon("briefcase", size=13, color="#2563EB")} Target role: AI Engineer
                  </span>
                  <span class="mockup-chip">
                    {svg_icon("map-pin", size=13, color="#2563EB")} Location: Dubai, UAE
                  </span>
                </div>

                <div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;padding:0.65rem 0.85rem;margin-bottom:0.85rem;">
                  <div style="display:flex;justify-content:space-between;font-size:0.78rem;font-weight:600;color:#0F172A;margin-bottom:6px;">
                    <span>Job matching in progress...</span>
                    <span style="color:#2563EB;">Analyzing relevance</span>
                  </div>
                  <div style="height:6px;background:#E2E8F0;border-radius:9999px;overflow:hidden;">
                    <div style="width:78%;height:100%;background:#2563EB;border-radius:9999px;"></div>
                  </div>
                </div>

                <div class="mockup-job-item">
                  <div>
                    <div style="font-weight:600;font-size:0.875rem;color:#0F172A;">Junior AI Engineer</div>
                    <div style="font-size:0.75rem;color:#64748B;">Example Technology &bull; Dubai, UAE &bull; Hybrid</div>
                  </div>
                  <div style="text-align:right;">
                    <span class="score-badge score-high">92% Match</span>
                  </div>
                </div>

                <div class="mockup-job-item">
                  <div>
                    <div style="font-weight:600;font-size:0.875rem;color:#0F172A;">Applied Machine Learning Engineer</div>
                    <div style="font-size:0.75rem;color:#64748B;">Sample Labs &bull; Remote &bull; Entry Level</div>
                  </div>
                  <div style="text-align:right;">
                    <span class="score-badge score-mod">78% Match</span>
                  </div>
                </div>
              </div>
            </div>
            """
        )


def render_how_it_works() -> None:
    st.markdown('<div id="how-it-works" style="height:2.25rem;"></div>', unsafe_allow_html=True)
    st.markdown(
        """
        <div class="section-eyebrow">Workflow</div>
        <h2 class="section-title">How It Works</h2>
        <p class="section-subtitle">Three structured steps from your resume to ranked, verified opportunities.</p>
        """,
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3, gap="medium")
    steps = [
        (
            "01",
            "upload",
            "Upload Resume & Set Goals",
            "Upload a PDF, DOCX, or TXT resume. Our parser extracts your skills, education, and experience while letting you refine target roles, locations, and work mode.",
        ),
        (
            "02",
            "globe",
            "Multi-Source Collection",
            "The pipeline queries enabled job portals, regional boards, remote networks, and direct company ATS career pages, filtering by 24-hour freshness and experience.",
        ),
        (
            "03",
            "check-circle",
            "Relevance Scoring & Tracking",
            "Each job is deduplicated and scored deterministically against your resume skills, title alignment, and location eligibility—ready for direct application and tracking.",
        ),
    ]
    for col, (num, icon_name, title, desc) in zip((c1, c2, c3), steps):
        with col:
            render_html(
                f"""
                <div class="saas-card saas-card-hover">
                  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.85rem;">
                    <div style="width:38px;height:38px;border-radius:8px;background:#EFF6FF;border:1px solid #BFDBFE;display:flex;align-items:center;justify-content:center;">
                      {svg_icon(icon_name, size=18, color="#2563EB")}
                    </div>
                    <span style="font-size:0.75rem;font-weight:700;color:#64748B;">STEP {num}</span>
                  </div>
                  <div style="font-weight:700;font-size:1rem;color:#0F172A;margin-bottom:0.4rem;">{title}</div>
                  <div style="font-size:0.875rem;color:#64748B;line-height:1.55;">{desc}</div>
                </div>
                """
            )


def render_features() -> None:
    st.markdown('<div id="features" style="height:2.25rem;"></div>', unsafe_allow_html=True)
    render_html(
        """
        <div class="section-eyebrow">Capabilities</div>
        <h2 class="section-title">Built for Focused, High-Signal Job Discovery</h2>
        <p class="section-subtitle">Every feature is backed by deterministic parsing, filtering, and local SQLite persistence.</p>
        """
    )

    features = [
        ("file-check", "Automated Resume Parsing", "Extracts skills, degrees, graduation year, and experience from PDF, DOCX, and TXT resumes without manual data entry."),
        ("clock", "24-Hour Freshness & Deduplication", "Prioritizes recently posted roles and removes cross-portal duplicates using normalized title, company, and location fingerprints."),
        ("shield-check", "Eligibility & Experience Filtering", "Excludes senior/lead titles when targeting entry-level roles and flags residency or visa restrictions transparently."),
        ("sliders", "Explainable Relevance Score", "Computes a 0–100% weighted score across skills, title, experience, location, education, and projects—showing exact skill gaps."),
    ]
    c1, c2 = st.columns(2, gap="medium")
    for idx, (icon_name, title, desc) in enumerate(features):
        with (c1 if idx % 2 == 0 else c2):
            render_html(
                f"""
                <div class="saas-card saas-card-hover" style="margin-bottom:0.85rem;">
                  <div style="display:flex;align-items:flex-start;gap:12px;">
                    <div style="width:36px;height:36px;border-radius:8px;background:#EFF6FF;border:1px solid #BFDBFE;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                      {svg_icon(icon_name, size=18, color="#2563EB")}
                    </div>
                    <div>
                      <div style="font-weight:700;font-size:0.95rem;color:#0F172A;margin-bottom:0.25rem;">{title}</div>
                      <div style="font-size:0.85rem;color:#64748B;line-height:1.55;">{desc}</div>
                    </div>
                  </div>
                </div>
                """
            )


def render_job_sources(cfg: dict, source_counts: dict) -> None:
    st.markdown('<div id="job-sources" style="height:2.25rem;"></div>', unsafe_allow_html=True)
    render_html(
        """
        <div class="section-eyebrow">Integrations</div>
        <h2 class="section-title">Opportunities Across Multiple Job Sources</h2>
        <p class="section-subtitle">Discover relevant opportunities from job platforms, company career pages, and remote hiring networks.</p>
        """
    )

    sources_cfg = cfg.get("sources", {})
    # Aggregate counts by source prefix (e.g. greenhouse:databricks -> greenhouse)
    agg_counts: dict[str, int] = {}
    for src_key, cnt in source_counts.items():
        base = src_key.split(":")[0].lower()
        agg_counts[base] = agg_counts.get(base, 0) + int(cnt)

    cols = st.columns(3, gap="medium")
    col_idx = 0
    for key, label, category, desc, icon_name in SOURCE_CATALOG:
        if key not in sources_cfg:
            continue
        enabled = bool(sources_cfg.get(key, {}).get("enabled", False))
        count = agg_counts.get(key, 0)
        status_badge = (
            '<span style="font-size:0.72rem;font-weight:600;padding:2px 8px;border-radius:9999px;background:#F0FDF4;color:#16A34A;border:1px solid #BBF7D0;">Active</span>'
            if enabled
            else '<span style="font-size:0.72rem;font-weight:600;padding:2px 8px;border-radius:9999px;background:#F1F5F9;color:#64748B;border:1px solid #E2E8F0;">Disabled</span>'
        )
        count_text = f"{count} jobs stored" if count > 0 else "Ready to collect"

        with cols[col_idx % 3]:
            render_html(
                f"""
                <div class="saas-card" style="margin-bottom:0.85rem;padding:1rem;">
                  <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.5rem;">
                    <div style="display:flex;align-items:center;gap:8px;">
                      {svg_icon(icon_name, size=16, color="#2563EB")}
                      <span style="font-weight:700;font-size:0.92rem;color:#0F172A;">{html.escape(label)}</span>
                    </div>
                    {status_badge}
                  </div>
                  <div style="font-size:0.75rem;color:#2563EB;font-weight:600;margin-bottom:0.3rem;">{html.escape(category)} &bull; {count_text}</div>
                  <div style="font-size:0.8rem;color:#64748B;line-height:1.45;">{html.escape(desc)}</div>
                </div>
                """
            )
        col_idx += 1

    st.markdown('<div style="height:1rem;"></div>', unsafe_allow_html=True)
    _, mid, _ = st.columns([1.2, 1.4, 1.2])
    with mid:
        if st.button("Open Job Discovery Workspace", key="sources_cta", type="primary", use_container_width=True):
            _go_workspace("Find Jobs")
            st.rerun()


def render_landing_page(cfg: dict, source_counts: dict) -> None:
    render_navbar()
    render_hero()
    render_how_it_works()
    render_features()
    render_job_sources(cfg, source_counts)
