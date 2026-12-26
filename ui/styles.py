"""Enterprise Blue & White SaaS Design System CSS for Personal AI Job Hunter."""

import streamlit as st


def render_html(markup: str) -> None:
    """Render multi-line HTML cleanly without CommonMark treating 4+ leading spaces as a code block."""
    cleaned = "\n".join(line.lstrip() for line in markup.splitlines() if line.strip())
    st.markdown(cleaned, unsafe_allow_html=True)


def inject_design_system() -> None:
    st.markdown(
        """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
  --blue-primary: #2563EB;
  --blue-hover: #1D4ED8;
  --blue-secondary: #3B82F6;
  --blue-light: #EFF6FF;
  --blue-border: #BFDBFE;
  --navy: #0F172A;
  --text-primary: #0F172A;
  --text-secondary: #64748B;
  --bg-page: #F8FAFC;
  --bg-white: #FFFFFF;
  --border: #E2E8F0;
  --success: #16A34A;
  --success-bg: #F0FDF4;
  --success-border: #BBF7D0;
  --warning: #F59E0B;
  --warning-bg: #FFFBEB;
  --error: #DC2626;
  --error-bg: #FEF2F2;
  --shadow-xs: 0 1px 2px rgba(15, 23, 42, 0.04);
  --shadow-sm: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
  --shadow-md: 0 4px 12px -2px rgba(15, 23, 42, 0.07), 0 2px 4px -2px rgba(15, 23, 42, 0.04);
}

html, body, [class*="css"], .stApp {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif !important;
  color: var(--text-primary);
}

.stApp {
  background-color: var(--bg-page) !important;
}

/* Tighten Streamlit default container padding while clearing top header */
.block-container {
  padding-top: 3.75rem !important;
  padding-bottom: 3rem !important;
  max-width: 1240px !important;
}

/* Hide default Streamlit chrome clutter while keeping sidebar toggle */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
.stDeployButton, div[data-testid="stDeployButton"] { display: none !important; }
header[data-testid="stHeader"] {
  background: rgba(248, 250, 252, 0.92) !important;
  backdrop-filter: blur(8px);
  height: 3rem !important;
}

/* Typography Hierarchy */
h1, h2, h3, h4 {
  color: var(--navy) !important;
  letter-spacing: -0.02em;
  font-weight: 700 !important;
}

p, li, span, label {
  line-height: 1.55;
}

/* Sidebar Styling */
section[data-testid="stSidebar"] {
  background-color: var(--bg-white) !important;
  border-right: 1px solid var(--border) !important;
}
section[data-testid="stSidebar"] .block-container {
  padding-top: 1.25rem !important;
  padding-left: 1rem !important;
  padding-right: 1rem !important;
}
section[data-testid="stSidebar"] .stButton > button {
  justify-content: flex-start !important;
  text-align: left !important;
  padding: 0.52rem 0.85rem !important;
  font-size: 0.875rem !important;
  border-radius: 8px !important;
  box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
  background-color: transparent !important;
  border: 1px solid transparent !important;
  color: #475569 !important;
  font-weight: 500 !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
  background-color: #F1F5F9 !important;
  color: #0F172A !important;
  border-color: transparent !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
  background-color: #EFF6FF !important;
  color: #2563EB !important;
  border: 1px solid #BFDBFE !important;
  font-weight: 600 !important;
  box-shadow: none !important;
}
section[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
  background-color: #DBEAFE !important;
  border-color: #93C5FD !important;
}
.sb-section-label {
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #94A3B8;
  margin: 0.75rem 0 0.35rem 0.45rem;
}
.sb-profile-card {
  background: #F8FAFC;
  border: 1px solid #E2E8F0;
  border-radius: 10px;
  padding: 0.85rem;
  margin-top: 0.75rem;
}
.sb-avatar {
  width: 36px;
  height: 36px;
  border-radius: 9999px;
  background: #EFF6FF;
  border: 1px solid #BFDBFE;
  color: #2563EB;
  font-weight: 700;
  font-size: 0.85rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

/* Primary & Secondary Buttons */
.stButton > button {
  font-family: 'Inter', sans-serif !important;
  font-weight: 600 !important;
  font-size: 0.875rem !important;
  border-radius: 8px !important;
  padding: 0.55rem 1.05rem !important;
  transition: background-color 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease !important;
}

.stButton > button[kind="primary"] {
  background-color: var(--blue-primary) !important;
  color: #FFFFFF !important;
  border: 1px solid var(--blue-primary) !important;
  box-shadow: var(--shadow-xs) !important;
}
.stButton > button[kind="primary"]:hover {
  background-color: var(--blue-hover) !important;
  border-color: var(--blue-hover) !important;
  box-shadow: 0 4px 10px rgba(37, 99, 235, 0.22) !important;
}

.stButton > button[kind="secondary"] {
  background-color: var(--bg-white) !important;
  color: var(--navy) !important;
  border: 1px solid var(--border) !important;
}
.stButton > button[kind="secondary"]:hover {
  background-color: var(--blue-light) !important;
  border-color: var(--blue-secondary) !important;
  color: var(--blue-primary) !important;
}

/* Inputs, Selectbox, Multiselect */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
  background-color: var(--bg-white) !important;
  border-color: var(--border) !important;
  border-radius: 8px !important;
}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within {
  border-color: var(--blue-primary) !important;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
}

/* File Uploader: Clean White Card + Light Blue Dashed Border */
section[data-testid="stFileUploaderDropzone"] {
  background-color: var(--bg-white) !important;
  border: 1.5px dashed #93C5FD !important;
  border-radius: 12px !important;
  padding: 1.5rem 1.25rem !important;
  transition: border-color 0.18s ease, background-color 0.18s ease !important;
}
section[data-testid="stFileUploaderDropzone"]:hover {
  background-color: var(--blue-light) !important;
  border-color: var(--blue-primary) !important;
}
section[data-testid="stFileUploaderDropzone"] button {
  background-color: var(--blue-light) !important;
  color: var(--blue-primary) !important;
  border: 1px solid var(--blue-border) !important;
  border-radius: 8px !important;
  font-weight: 600 !important;
}

/* Metric Cards */
div[data-testid="stMetric"] {
  background-color: var(--bg-white) !important;
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
  padding: 0.9rem 1rem !important;
  box-shadow: var(--shadow-xs) !important;
}
div[data-testid="stMetricLabel"] {
  color: var(--text-secondary) !important;
  font-size: 0.8rem !important;
  font-weight: 500 !important;
}
div[data-testid="stMetricValue"] {
  color: var(--navy) !important;
  font-size: 1.55rem !important;
  font-weight: 700 !important;
}

/* Expander */
div[data-testid="stExpander"] {
  background-color: var(--bg-white) !important;
  border: 1px solid var(--border) !important;
  border-radius: 10px !important;
  box-shadow: var(--shadow-xs) !important;
}

/* Navigation Bar */
.saas-navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--bg-white);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 0.75rem 1.25rem;
  margin-bottom: 1.5rem;
  box-shadow: var(--shadow-xs);
}
.saas-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  font-weight: 700;
  font-size: 1rem;
  color: var(--navy);
}
.saas-nav-links {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--text-secondary);
}
.saas-nav-links a {
  color: var(--text-secondary);
  text-decoration: none;
  transition: color 0.15s ease;
}
.saas-nav-links a:hover {
  color: var(--blue-primary);
}

/* Hero Section */
.hero-kicker {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: var(--blue-light);
  color: var(--blue-primary);
  border: 1px solid var(--blue-border);
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  padding: 4px 10px;
  border-radius: 6px;
  margin-bottom: 1rem;
}
.hero-h1 {
  font-size: 2.65rem;
  font-weight: 800;
  line-height: 1.15;
  color: var(--navy);
  letter-spacing: -0.03em;
  margin: 0 0 1rem 0;
}
.hero-desc {
  font-size: 1.0625rem;
  line-height: 1.65;
  color: var(--text-secondary);
  margin: 0 0 1.25rem 0;
  max-width: 560px;
}
.hero-subnote {
  font-size: 0.85rem;
  color: var(--text-secondary);
  font-weight: 500;
  margin-top: 0.6rem;
}

/* Mockup Preview Card on Hero Right */
.mockup-shell {
  background: var(--bg-white);
  border: 1px solid var(--border);
  border-radius: 12px;
  box-shadow: var(--shadow-md);
  overflow: hidden;
}
.mockup-topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.65rem 1rem;
  background: var(--bg-page);
  border-bottom: 1px solid var(--border);
  font-size: 0.75rem;
  color: var(--text-secondary);
  font-weight: 600;
}
.mockup-body {
  padding: 1rem;
}
.mockup-status-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 0.85rem;
}
.mockup-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 0.75rem;
  font-weight: 500;
  padding: 4px 9px;
  border-radius: 6px;
  background: var(--blue-light);
  color: var(--blue-primary);
  border: 1px solid var(--blue-border);
}
.mockup-chip-success {
  background: var(--success-bg);
  color: var(--success);
  border-color: var(--success-border);
}
.mockup-job-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  padding: 0.7rem 0.85rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  margin-bottom: 0.55rem;
  background: var(--bg-white);
}
.mockup-job-item:last-child {
  margin-bottom: 0;
}

/* Surface Cards */
.saas-card {
  background: var(--bg-white);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.25rem;
  box-shadow: var(--shadow-xs);
  height: 100%;
}
.saas-card-hover {
  transition: border-color 0.18s ease, box-shadow 0.18s ease, transform 0.18s ease;
}
.saas-card-hover:hover {
  border-color: var(--blue-secondary);
  box-shadow: var(--shadow-md);
  transform: translateY(-1px);
}

/* Section Headers */
.section-eyebrow {
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--blue-primary);
  margin-bottom: 0.35rem;
}
.section-title {
  font-size: 1.65rem;
  font-weight: 700;
  color: var(--navy);
  margin: 0 0 0.4rem 0;
}
.section-subtitle {
  font-size: 0.95rem;
  color: var(--text-secondary);
  margin: 0 0 1.25rem 0;
}

/* Processing Timeline */
.stage-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0.6rem 0.85rem;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-white);
  margin-bottom: 0.45rem;
  font-size: 0.875rem;
}
.stage-active {
  border-color: var(--blue-primary);
  background: var(--blue-light);
}
.stage-done {
  border-color: var(--success-border);
  background: var(--success-bg);
}
.stage-failed {
  border-color: #FECACA;
  background: var(--error-bg);
}

/* Job Listing Card */
.job-card-enterprise {
  background: var(--bg-white);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 1.25rem;
  margin-bottom: 0.85rem;
  box-shadow: var(--shadow-xs);
  transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
.job-card-enterprise:hover {
  border-color: var(--blue-secondary);
  box-shadow: var(--shadow-md);
}
.company-avatar {
  width: 42px;
  height: 42px;
  border-radius: 9px;
  background: var(--blue-light);
  border: 1px solid var(--blue-border);
  color: var(--blue-primary);
  font-weight: 700;
  font-size: 0.95rem;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.job-card-title {
  font-size: 1.0625rem;
  font-weight: 700;
  color: var(--navy);
  margin: 0 0 0.2rem 0;
}
.job-card-meta {
  font-size: 0.85rem;
  color: var(--text-secondary);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

/* Match Score Badges & Circular Ring */
.score-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 9999px;
  font-size: 0.8rem;
  font-weight: 700;
}
.score-high {
  background: var(--success-bg);
  color: var(--success);
  border: 1px solid var(--success-border);
}
.score-mod {
  background: var(--blue-light);
  color: var(--blue-primary);
  border: 1px solid var(--blue-border);
}
.score-low {
  background: #F1F5F9;
  color: #475569;
  border: 1px solid var(--border);
}

/* Skill Pills */
.skill-pill {
  display: inline-block;
  font-size: 0.75rem;
  font-weight: 500;
  padding: 3px 9px;
  border-radius: 6px;
  margin: 2px 4px 2px 0;
}
.skill-pill-matched {
  background: var(--blue-light);
  color: var(--blue-primary);
  border: 1px solid var(--blue-border);
}
.skill-pill-missing {
  background: #F8FAFC;
  color: var(--text-secondary);
  border: 1px solid var(--border);
}
.meta-pill {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 0.75rem;
  font-weight: 500;
  color: var(--text-secondary);
  background: var(--bg-page);
  border: 1px solid var(--border);
  padding: 2px 8px;
  border-radius: 6px;
}

/* Primary Link Button */
.btn-apply-link {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  background: var(--blue-primary);
  color: #FFFFFF !important;
  font-size: 0.85rem;
  font-weight: 600;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  text-decoration: none !important;
  transition: background-color 0.15s ease;
}
.btn-apply-link:hover {
  background: var(--blue-hover);
}

/* Empty & Error States */
.empty-state-box {
  background: var(--bg-white);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 2.5rem 1.5rem;
  text-align: center;
  margin: 1rem 0;
}
.empty-state-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: var(--blue-light);
  border: 1px solid var(--blue-border);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 0.85rem;
}
.empty-state-title {
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--navy);
  margin-bottom: 0.35rem;
}
.empty-state-desc {
  font-size: 0.9rem;
  color: var(--text-secondary);
  max-width: 440px;
  margin: 0 auto 1rem auto;
}

/* Reduced Motion Support */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    transition: none !important;
    animation: none !important;
  }
}

/* Responsive Tablet & Mobile */
@media (max-width: 992px) {
  .hero-h1 {
    font-size: 2.1rem;
  }
  .saas-nav-links {
    display: none;
  }
}
@media (max-width: 640px) {
  .block-container {
    padding-left: 0.85rem !important;
    padding-right: 0.85rem !important;
  }
  .hero-h1 {
    font-size: 1.75rem;
  }
  .job-card-enterprise {
    padding: 1rem;
  }
}
</style>
        """,
        unsafe_allow_html=True,
    )
