"""Workspace, Processing, and Job Results UI for Personal AI Job Hunter."""

from datetime import datetime, timezone
from pathlib import Path
import html
import pandas as pd
import streamlit as st

from jobhunter.db import (
    dashboard_rows,
    update_job_state,
    get_collection_runs,
    get_source_counts,
)
from jobhunter.filters import (
    parse_dt,
    is_eligible_for_india_applicant,
    extract_experience,
    max_allowed_experience,
    experience_matches_candidate,
)
from jobhunter.match import score_job
from jobhunter.pipeline import run_pipeline
from jobhunter.resume.parser import extract_resume_text
from jobhunter.resume.ai_agent import AIResumeAgent
from ui.icons import svg_icon
from ui.styles import render_html
from ui.navigation import navigate_to


EXPERIENCE_LEVELS = {
    "Internship": 0.0,
    "Fresher": 0.5,
    "Entry Level": 1.0,
    "Junior": 1.5,
    "Mid Level": 3.0,
    "Senior": 5.0,
}


class RowJob:
    """Lightweight adapter for scoring and eligibility helpers."""

    def __init__(self, r: dict):
        self.title = r.get("title", "")
        self.description = r.get("description", "")
        self.location = r.get("location", "")
        self.country = r.get("country", "")
        self.remote_type = r.get("remote_type", "")
        self.required_experience_min = r.get("required_experience_min")
        self.required_experience_max = r.get("required_experience_max")
        self.remote_eligibility = r.get("remote_eligibility", "unknown")
        self.url = r.get("url", "")


def _format_bytes(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.2f} MB"


def _job_age_hours(r: dict, now_utc: datetime) -> float:
    dt = parse_dt(r.get("posted_at")) or parse_dt(r.get("first_seen_at"))
    if dt:
        return max((now_utc - dt).total_seconds() / 3600.0, 0.0)
    return 999.0


def _format_posted(r: dict, now_utc: datetime) -> str:
    dt = parse_dt(r.get("posted_at")) or parse_dt(r.get("first_seen_at"))
    if not dt:
        return str(r.get("posted_at") or "Date unavailable")
    diff_h = (now_utc - dt).total_seconds() / 3600.0
    if diff_h < 1:
        return f"{max(int(diff_h * 60), 1)}m ago"
    if diff_h < 24:
        return f"{int(diff_h)}h ago"
    if diff_h < 48:
        return "1 day ago"
    return f"{int(diff_h / 24)}d ago ({dt.strftime('%b %d')})"


def _exp_label_for_job(r: dict) -> str:
    mn = r.get("required_experience_min")
    mx = r.get("required_experience_max")
    if mn is None and mx is None:
        return ""
    if mn == 0 or (mn is not None and mn <= 1):
        return "Entry Level / 0-1 yr"
    if mx is not None:
        return f"{int(mn) if float(mn).is_integer() else mn}-{int(mx) if float(mx).is_integer() else mx} yrs"
    return f"{int(mn) if float(mn).is_integer() else mn}+ yrs"


def _render_empty_state(icon_name: str, title: str, desc: str, cta_label: str = "", cta_key: str = "", on_click=None) -> None:
    render_html(
        f"""
        <div class="empty-state-box">
          <div class="empty-state-icon">{svg_icon(icon_name, size=22, color="#2563EB")}</div>
          <div class="empty-state-title">{html.escape(title)}</div>
          <div class="empty-state-desc">{html.escape(desc)}</div>
        </div>
        """
    )
    if cta_label and cta_key:
        _, mid, _ = st.columns([1.4, 1.2, 1.4])
        with mid:
            if st.button(cta_label, key=cta_key, type="primary", use_container_width=True):
                if on_click:
                    on_click()
                st.rerun()


def _enrich_jobs(raw_rows: list[dict], cand: dict | None, cfg: dict) -> pd.DataFrame:
    if not raw_rows:
        return pd.DataFrame()
    now_utc = datetime.now(timezone.utc)
    active_cand = cand or {
        "name": "Candidate",
        "experience_years": 0.5,
        "skills": [],
        "target_roles": [],
    }
    enriched = []
    cand_exp = float(active_cand.get("experience_years", 0.5))
    for row in raw_rows:
        r = dict(row)
        if r.get("required_experience_min") is None:
            mn, mx = extract_experience(f"{r.get('title', '')} {r.get('description', '')}")
            r["required_experience_min"] = mn
            r["required_experience_max"] = mx
        rj = RowJob(r)
        m = score_job(rj, active_cand, cfg)
        r["match_score"] = float(m.get("score", 0))
        ms = m.get("matched_skills", [])
        mis = m.get("missing_skills", [])
        r["matched_skills_list"] = ms if isinstance(ms, list) else [x.strip() for x in str(ms).split(",") if x.strip()]
        r["missing_skills_list"] = mis if isinstance(mis, list) else [x.strip() for x in str(mis).split(",") if x.strip()]
        r["matched_skills"] = ", ".join(r["matched_skills_list"])
        r["missing_skills"] = ", ".join(r["missing_skills_list"])
        r["resume_suggestion"] = m.get("resume_suggestion", "")
        r["why_match"] = m.get("why_match", "")
        r["breakdown"] = m.get("breakdown", {})
        r["age_hours"] = _job_age_hours(r, now_utc)
        r["posted_ago"] = _format_posted(r, now_utc)
        r["exp_display"] = _exp_label_for_job(r)
        r["exp_matches"] = experience_matches_candidate(r.get("required_experience_min"), cand_exp)
        eligible_india, india_reason = is_eligible_for_india_applicant(rj)
        r["india_eligible"] = eligible_india
        r["india_reason"] = india_reason
        enriched.append(r)
    return pd.DataFrame(enriched)


@st.dialog("Job Details & Relevance Breakdown", width="large")
def _show_job_details_modal(job: dict, db: Path) -> None:
    title = html.escape(str(job.get("title") or "Untitled Role"))
    company = html.escape(str(job.get("company") or "Company"))
    location = html.escape(str(job.get("location") or "Not specified"))
    work_mode = html.escape(str(job.get("remote_type") or "Not specified"))
    source = html.escape(str(job.get("source") or "Unknown").upper())
    posted = html.escape(str(job.get("posted_ago") or ""))
    url = str(job.get("url") or "#")
    score = float(job.get("match_score") or 0)

    badge_cls = "score-high" if score >= 75 else ("score-mod" if score >= 50 else "score-low")
    render_html(
        f"""
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;margin-bottom:0.75rem;">
          <div>
            <h3 style="margin:0;color:#0F172A;">{title}</h3>
            <div style="color:#64748B;font-size:0.9rem;margin-top:4px;">{company} &bull; {location} &bull; {work_mode}</div>
          </div>
          <span class="score-badge {badge_cls}">{score:.1f}% Relevance</span>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:1rem;">
          <span class="meta-pill">Source: {source}</span>
          <span class="meta-pill">Posted: {posted}</span>
          {f'<span class="meta-pill">Experience: {html.escape(job["exp_display"])}</span>' if job.get("exp_display") else ''}
          <span class="meta-pill">{"Eligible from India" if job.get("india_eligible") else html.escape(job.get("india_reason", ""))}</span>
        </div>
        """
    )

    # Relevance Breakdown (strictly from backend score_job breakdown)
    bd = job.get("breakdown") or {}
    if bd:
        st.markdown("**Relevance Breakdown** *(deterministic alignment score, not a hiring probability)*")
        b1, b2, b3, b4 = st.columns(4)
        b1.metric("Skills Matched", f"{bd.get('skills_pct', 0)}%")
        b2.metric("Job Title Relevance", f"{bd.get('title_pct', 0)}%")
        b3.metric("Experience Relevance", f"{bd.get('experience_pct', 0)}%")
        b4.metric("Location Compatibility", f"{bd.get('location_pct', 0)}%")

    matched = job.get("matched_skills_list") or []
    missing = job.get("missing_skills_list") or []
    if matched:
        pills = "".join(f'<span class="skill-pill skill-pill-matched">{html.escape(s)}</span>' for s in matched)
        st.markdown(f"<div style='margin-top:0.5rem;'><strong>Matched Skills:</strong><br>{pills}</div>", unsafe_allow_html=True)
    if missing:
        pills = "".join(f'<span class="skill-pill skill-pill-missing">{html.escape(s)}</span>' for s in missing)
        st.markdown(f"<div style='margin-top:0.5rem;'><strong>Missing / Additional Qualifications:</strong><br>{pills}</div>", unsafe_allow_html=True)
    if job.get("resume_suggestion"):
        st.info(job["resume_suggestion"])

    st.markdown("---")
    st.markdown("**Complete Job Description**")
    desc = str(job.get("description") or "").strip()
    if desc:
        if "<" in desc and ">" in desc:
            from bs4 import BeautifulSoup
            import re
            clean_txt = BeautifulSoup(desc, "html.parser").get_text(separator="\n")
            desc = re.sub(r"\n{3,}", "\n\n", clean_txt).strip()
        render_html(f"<div style='max-height:260px;overflow-y:auto;padding:0.85rem;background:#F8FAFC;border:1px solid #E2E8F0;border-radius:8px;font-size:0.86rem;color:#334155;white-space:pre-wrap;'>{html.escape(desc)}</div>")
    else:
        st.caption("Full description text was not provided by the source feed. Click below to view on the original site.")

    st.markdown("---")
    act1, act2, act3 = st.columns([1.4, 1.1, 1.3])
    with act1:
        statuses = ["Not Applied", "Applied", "Interview", "Rejected", "Offer"]
        cur_status = job.get("application_status") or "Not Applied"
        idx = statuses.index(cur_status) if cur_status in statuses else 0
        new_status = st.selectbox("Application Status", statuses, index=idx, key=f"modal_status_{job['id']}")
    with act2:
        st.write("")
        is_saved = st.checkbox("Save Job", value=bool(job.get("saved")), key=f"modal_save_{job['id']}")
    with act3:
        st.write("")
        if st.button("Save Tracking State", key=f"modal_save_btn_{job['id']}", use_container_width=True):
            update_job_state(db, int(job["id"]), new_status, is_saved)
            st.success("Updated!")
            st.rerun()

    st.markdown(
        f'<div style="margin-top:0.75rem;"><a href="{html.escape(url)}" target="_blank" class="btn-apply-link" style="width:100%;">Apply on Company Website {svg_icon("external-link", size=14, color="#FFFFFF")}</a></div>',
        unsafe_allow_html=True,
    )


def _render_job_card(row: dict, db: Path, key_prefix: str) -> None:
    score = float(row.get("match_score") or 0)
    badge_cls = "score-high" if score >= 75 else ("score-mod" if score >= 50 else "score-low")
    title = html.escape(str(row.get("title") or "Untitled Role"))
    company = html.escape(str(row.get("company") or "Company"))
    initials = "".join(w[0].upper() for w in company.split()[:2] if w) or "AI"
    location = html.escape(str(row.get("location") or "Location not listed"))
    work_mode = html.escape(str(row.get("remote_type") or "On-site"))
    posted = html.escape(str(row.get("posted_ago") or ""))
    source = html.escape(str(row.get("source") or "").split(":")[0].upper())
    url = str(row.get("url") or "#")
    status = html.escape(str(row.get("application_status") or "Not Applied"))
    exp_txt = html.escape(str(row.get("exp_display") or ""))
    matched = (row.get("matched_skills_list") or [])[:6]

    skills_html = "".join(f'<span class="skill-pill skill-pill-matched">{html.escape(s)}</span>' for s in matched)
    if not skills_html:
        skills_html = '<span class="skill-pill skill-pill-missing">General role alignment</span>'

    render_html(
        f"""
        <div class="job-card-enterprise">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;flex-wrap:wrap;">
            <div style="display:flex;align-items:flex-start;gap:12px;">
              <div class="company-avatar">{initials}</div>
              <div>
                <div class="job-card-title">{title}</div>
                <div class="job-card-meta">
                  <span>{company}</span>
                  <span>&bull;</span>
                  <span>{location}</span>
                  <span>&bull;</span>
                  <span>{work_mode}</span>
                </div>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:8px;">
              <span class="score-badge {badge_cls}">{score:.0f}% Relevance</span>
            </div>
          </div>

          <div style="display:flex;flex-wrap:wrap;gap:6px;margin:0.75rem 0 0.6rem 0;">
            <span class="meta-pill">Source: {source}</span>
            <span class="meta-pill">Posted: {posted}</span>
            {f'<span class="meta-pill">{exp_txt}</span>' if exp_txt else ''}
            <span class="meta-pill">Status: {status}</span>
          </div>

          <div>{skills_html}</div>
        </div>
        """
    )

    c_apply, c_det, c_save, _ = st.columns([1.05, 1.05, 1.0, 2.2])
    with c_apply:
        st.markdown(
            f'<a href="{html.escape(url)}" target="_blank" class="btn-apply-link" style="width:100%;">Apply Now {svg_icon("external-link", size=14, color="#FFFFFF")}</a>',
            unsafe_allow_html=True,
        )
    with c_det:
        if st.button("View Details", key=f"{key_prefix}_det_{row['id']}", use_container_width=True):
            _show_job_details_modal(row, db)
    with c_save:
        saved_now = bool(row.get("saved"))
        btn_label = "Saved" if saved_now else "Save Job"
        if st.button(btn_label, key=f"{key_prefix}_save_{row['id']}", use_container_width=True):
            update_job_state(db, int(row["id"]), row.get("application_status") or "Not Applied", not saved_now)
            st.rerun()


def _render_sidebar(db: Path, cand: dict | None, current: str | None = None) -> str:
    with st.sidebar:
        render_html(
            f"""
            <div style="display:flex;align-items:center;gap:10px;padding:0.25rem 0.25rem 0.75rem 0.25rem;border-bottom:1px solid #E2E8F0;margin-bottom:0.6rem;">
              {svg_icon("logo", size=30)}
              <div>
                <div style="font-weight:700;font-size:0.95rem;color:#0F172A;line-height:1.2;">Personal AI Job Hunter</div>
                <div style="font-size:0.72rem;color:#64748B;">Career Intelligence</div>
              </div>
            </div>
            """
        )

        if st.button("← Back to Landing Page", key="sb_home", use_container_width=True):
            navigate_to("landing")

        current = current or st.session_state.get("workspace_tab", "Find Jobs")

        render_html('<div class="sb-section-label">Workspace</div>')
        for tab in ["Overview", "Find Jobs", "My Resume", "Saved Jobs"]:
            is_active = current == tab
            if st.button(
                tab,
                key=f"sb_nav_{tab.lower().replace(' ', '_')}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                navigate_to("workspace", tab)

        render_html('<div class="sb-section-label">System</div>')
        for tab in ["Search History", "Settings"]:
            is_active = current == tab
            if st.button(
                tab,
                key=f"sb_nav_{tab.lower().replace(' ', '_')}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
            ):
                navigate_to("workspace", tab)

        if cand:
            c_name = html.escape(str(cand.get("name", "Candidate")))
            initials = "".join(w[0].upper() for w in c_name.split()[:2] if w) or "AI"
            skills_cnt = len(cand.get("skills", []))
            roles_cnt = len(cand.get("target_roles", []))
            exp_val = float(cand.get("experience_years", 0.5))
            exp_txt = "Fresher" if exp_val <= 0.5 else f"{exp_val} yrs"
            render_html(
                f"""
                <div class="sb-profile-card">
                  <div style="display:flex;align-items:center;gap:10px;margin-bottom:0.65rem;">
                    <div class="sb-avatar">{initials}</div>
                    <div style="min-width:0;">
                      <div style="font-weight:700;font-size:0.85rem;color:#0F172A;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">{c_name}</div>
                      <div style="display:flex;align-items:center;gap:5px;font-size:0.72rem;color:#16A34A;font-weight:600;">
                        <span style="width:6px;height:6px;border-radius:9999px;background:#16A34A;display:inline-block;"></span>
                        Active Profile &bull; {exp_txt}
                      </div>
                    </div>
                  </div>
                  <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;border-top:1px solid #E2E8F0;padding-top:0.55rem;">
                    <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:6px;padding:0.35rem 0.5rem;text-align:center;">
                      <div style="font-weight:700;font-size:0.9rem;color:#2563EB;">{skills_cnt}</div>
                      <div style="font-size:0.68rem;color:#64748B;">Skills</div>
                    </div>
                    <div style="background:#FFFFFF;border:1px solid #E2E8F0;border-radius:6px;padding:0.35rem 0.5rem;text-align:center;">
                      <div style="font-weight:700;font-size:0.9rem;color:#0F172A;">{roles_cnt}</div>
                      <div style="font-size:0.68rem;color:#64748B;">Target Roles</div>
                    </div>
                  </div>
                </div>
                """
            )
        else:
            render_html(
                """
                <div class="sb-profile-card">
                  <div style="font-weight:600;font-size:0.82rem;color:#0F172A;">No Resume Uploaded</div>
                  <div style="font-size:0.75rem;color:#64748B;margin-top:2px;">Upload a resume in Find Jobs to start matching.</div>
                </div>
                """
            )

    return st.session_state.get("workspace_tab", "Find Jobs")


def _render_resume_uploader(cand: dict | None) -> dict | None:
    render_html(
        f"""
        <div class="saas-card" style="margin-bottom:1rem;">
          <div style="display:flex;align-items:center;gap:10px;margin-bottom:0.35rem;">
            {svg_icon("upload", size=18, color="#2563EB")}
            <span style="font-weight:700;font-size:1rem;color:#0F172A;">Upload Your Resume</span>
          </div>
          <div style="font-size:0.85rem;color:#64748B;">
            Drag and drop your resume here or browse files. Supported formats: PDF, DOCX, TXT (up to 200 MB).
          </div>
        </div>
        """
    )

    col_up, col_act = st.columns([3, 1.2])
    with col_up:
        uploaded = st.file_uploader(
            "Drag and drop your resume here or browse files",
            type=["pdf", "docx", "txt"],
            label_visibility="collapsed",
            key="workspace_resume_uploader",
        )
    with col_act:
        default_pdf = Path("resume/Mohammed_Shahzad_Resume.pdf")
        if default_pdf.exists():
            if st.button("Use Sample Resume", key="btn_sample_resume", use_container_width=True):
                raw = extract_resume_text(default_pdf)
                profile = AIResumeAgent().analyze(raw, filename=default_pdf.name)
                st.session_state["active_candidate"] = profile
                st.session_state["resume_meta"] = {
                    "name": default_pdf.name,
                    "size": _format_bytes(default_pdf.stat().st_size),
                }
                st.session_state["custom_roles"] = []
                st.session_state["custom_locs"] = []
                st.rerun()
        if cand is not None:
            if st.button("Clear / Replace Resume", key="btn_clear_resume", use_container_width=True):
                st.session_state["active_candidate"] = None
                st.session_state["resume_meta"] = None
                st.session_state["last_uploaded_key"] = None
                st.rerun()

    if uploaded is not None:
        up_key = f"{uploaded.name}:{uploaded.size}"
        if st.session_state.get("last_uploaded_key") != up_key:
            try:
                with st.spinner("Analyzing resume and extracting skills..."):
                    data = uploaded.read()
                    raw = extract_resume_text(data, filename=uploaded.name)
                    if not raw or not raw.strip():
                        st.error("We could not extract readable text from this file. Please try another PDF, DOCX, or TXT.")
                    else:
                        profile = AIResumeAgent().analyze(raw, filename=uploaded.name)
                        st.session_state["active_candidate"] = profile
                        st.session_state["resume_meta"] = {
                            "name": uploaded.name,
                            "size": _format_bytes(uploaded.size),
                        }
                        st.session_state["last_uploaded_key"] = up_key
                        st.session_state["custom_roles"] = []
                        st.session_state["custom_locs"] = []
                        st.rerun()
            except Exception as exc:
                st.error(f"Resume parsing failed: {exc}")

    cand = st.session_state.get("active_candidate")
    meta = st.session_state.get("resume_meta")
    if cand and meta:
        render_html(
            f"""
            <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;
                        background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;padding:0.65rem 1rem;margin-top:0.5rem;">
              <div style="display:flex;align-items:center;gap:8px;color:#16A34A;font-weight:600;font-size:0.875rem;">
                {svg_icon("check-circle", size=16, color="#16A34A")}
                <span>Resume Uploaded Successfully</span>
              </div>
              <div style="font-size:0.8rem;color:#475569;">
                <strong>{html.escape(meta['name'])}</strong> ({html.escape(meta['size'])}) &bull; {html.escape(cand.get('name', 'Candidate'))}
              </div>
            </div>
            """
        )
    return cand


def _render_find_jobs(db: Path, cfg: dict, cand: dict | None) -> None:
    st.markdown(
        """
        <div class="section-eyebrow">Job Discovery Workspace</div>
        <h2 class="section-title">Your Career Goals. Your Personal Job Hunter.</h2>
        <p class="section-subtitle">Tell us what you're looking for. Our AI will analyze your profile and discover opportunities that align with your career goals.</p>
        """,
        unsafe_allow_html=True,
    )

    cand = _render_resume_uploader(cand)

    if cand is None:
        _render_empty_state(
            "upload",
            "Your Job Search Starts Here",
            "Upload your resume to help your AI job hunter understand your skills and experience.",
        )
        return

    with st.expander("Extracted Profile Summary & Skills", expanded=False):
        p1, p2, p3, p4 = st.columns(4)
        p1.metric("Candidate", cand.get("name", "Candidate"))
        exp_val = float(cand.get("experience_years", 0))
        p2.metric("Experience", "Fresher (0-6m)" if exp_val <= 0.5 else f"{exp_val} yrs")
        edu = cand.get("education", {})
        p3.metric("Education", f"{edu.get('degree', 'Degree')} ({edu.get('year', '')})")
        p4.metric("Skills Extracted", str(len(cand.get("skills", []))))
        if cand.get("summary"):
            st.write(cand["summary"])

    # Target Job Preferences
    st.markdown('<div style="height:0.75rem;"></div>', unsafe_allow_html=True)
    st.markdown("#### Target Job Preferences")

    inferred_roles = cand.get("target_roles") or ["AI Engineer", "Machine Learning Engineer", "Data Scientist"]
    role_options = list(dict.fromkeys(
        st.session_state.get("custom_roles", [])
        + inferred_roles
        + [
            "AI Engineer", "Machine Learning Engineer", "Data Scientist",
            "Junior AI Engineer", "Generative AI Engineer", "LLM Engineer",
            "RAG Engineer", "Computer Vision Engineer", "AI Intern", "Python Developer",
        ]
    ))

    inferred_locs = cand.get("suggested_locations") or ["India", "Dubai", "UAE", "Saudi Arabia", "Remote"]
    loc_options = list(dict.fromkeys(
        st.session_state.get("custom_locs", [])
        + inferred_locs
        + ["India", "Bengaluru", "Hyderabad", "Pune", "Dubai", "UAE", "Saudi Arabia", "Remote", "Worldwide"]
    ))

    c_role, c_loc = st.columns(2, gap="medium")
    with c_role:
        selected_roles = st.multiselect(
            "Target Job Title",
            options=role_options,
            default=inferred_roles[:4],
            placeholder="e.g. AI Engineer, Machine Learning Engineer, Data Scientist",
        )
        new_role = st.text_input("Add custom job title", placeholder="e.g. Applied AI Engineer", key="add_role_input")
        if new_role.strip() and st.button("Add Title", key="btn_add_role"):
            if new_role.strip() not in st.session_state["custom_roles"]:
                st.session_state["custom_roles"].append(new_role.strip())
                st.rerun()

    with c_loc:
        selected_locs = st.multiselect(
            "Preferred Location",
            options=loc_options,
            default=inferred_locs[:4],
            placeholder="e.g. India, Dubai, UAE, Saudi Arabia, Remote",
        )
        new_loc = st.text_input("Add custom location", placeholder="e.g. Singapore", key="add_loc_input")
        if new_loc.strip() and st.button("Add Location", key="btn_add_loc"):
            if new_loc.strip() not in st.session_state["custom_locs"]:
                st.session_state["custom_locs"].append(new_loc.strip())
                st.rerun()

    c_exp, c_work = st.columns(2, gap="medium")
    with c_exp:
        cand_exp = float(cand.get("experience_years", 0.5))
        default_exp_name = "Internship" if cand_exp == 0 else ("Fresher" if cand_exp <= 0.5 else ("Entry Level" if cand_exp <= 1.0 else ("Junior" if cand_exp <= 2.0 else ("Mid Level" if cand_exp <= 4.0 else "Senior"))))
        exp_choice = st.selectbox(
            "Experience Level (from Resume or Custom)",
            options=list(EXPERIENCE_LEVELS.keys()),
            index=list(EXPERIENCE_LEVELS.keys()).index(default_exp_name),
        )
        chosen_exp = st.number_input(
            "Exact Experience (Years)",
            min_value=0.0,
            max_value=20.0,
            value=float(cand_exp if st.session_state.get("exp_synced_from_resume") else EXPERIENCE_LEVELS[exp_choice]),
            step=0.5,
            help="Jobs requiring more experience than your level (+0.5 yr buffer for entry-level) are filtered out.",
        )
        cand["experience_years"] = float(chosen_exp)
        st.caption(f"Matching jobs requiring ≤ **{max_allowed_experience(chosen_exp)} years** (resume detected: {cand_exp} yrs).")
    with c_work:
        work_prefs = st.multiselect(
            "Work Preference",
            options=["Remote", "Hybrid", "On-site"],
            default=["Remote", "Hybrid", "On-site"],
        )

    # Start Job Search CTA
    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)
    is_searching = st.session_state.get("is_searching", False)
    btn_col, info_col = st.columns([1.4, 2.6])
    with btn_col:
        start_search = st.button(
            "Find Matching Jobs",
            key="btn_find_matching_jobs",
            type="primary",
            disabled=is_searching,
            use_container_width=True,
        )
    with info_col:
        st.caption("Searches all enabled job portals and company career pages for postings matching your profile.")

    if start_search:
        if not selected_roles or not selected_locs:
            _render_empty_state(
                "sliders",
                "Tell Us What You're Looking For",
                "Choose your preferred job titles and locations to discover relevant opportunities.",
            )
        else:
            st.session_state["is_searching"] = True
            st.markdown("---")
            st.markdown("### Discovering Opportunities for You")
            st.caption("Your AI job hunter is searching available job sources and analyzing opportunities against your profile.")

            progress_bar = st.progress(0, text="Initializing discovery pipeline...")
            stage_box = st.empty()
            metrics_box = st.empty()

            stages = [
                ("resume", "1. Resume Analysis", "done"),
                ("skills", "2. Skills and Experience Extraction", "done"),
                ("source_discovery", "3. Job Source Discovery", "pending"),
                ("collecting", "4. Job Collection", "pending"),
                ("dedup", "5. Duplicate Detection", "pending"),
                ("matching", "6. Resume-to-Job Matching", "pending"),
                ("ranking", "7. Final Job Ranking", "pending"),
            ]
            stage_state = {k: status for k, _, status in stages}
            telemetry = {"discovered": 0, "analyzed": 0, "matching": 0, "sources_done": 0, "sources_total": 0, "errors": []}

            def _draw_progress():
                html_rows = []
                for k, label, _ in stages:
                    st_val = stage_state[k]
                    cls = "stage-done" if st_val == "done" else ("stage-active" if st_val == "active" else ("stage-failed" if st_val == "failed" else ""))
                    badge = "Completed" if st_val == "done" else ("In Progress" if st_val == "active" else ("Failed" if st_val == "failed" else "Pending"))
                    html_rows.append(f'<div class="stage-row {cls}"><span>{label}</span><strong>{badge}</strong></div>')
                stage_box.markdown("".join(html_rows), unsafe_allow_html=True)
                with metrics_box.container():
                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Jobs Discovered", telemetry["discovered"])
                    m2.metric("Jobs Analyzed", telemetry["analyzed"])
                    m3.metric("Matching Opportunities", telemetry["matching"])
                    m4.metric("Sources Checked", f"{telemetry['sources_done']}/{telemetry['sources_total']}" if telemetry["sources_total"] else "0")

            def _on_progress(event: str, payload: dict):
                if event == "source_discovery":
                    stage_state["source_discovery"] = "active"
                    progress_bar.progress(15, text="Discovering enabled job sources...")
                elif event == "collecting_start":
                    stage_state["source_discovery"] = "done"
                    stage_state["collecting"] = "active"
                    telemetry["sources_total"] = payload.get("total_sources", 0)
                    progress_bar.progress(25, text="Collecting live job postings...")
                elif event in ("collecting_source", "collecting_source_done"):
                    idx = payload.get("index", 0)
                    tot = max(payload.get("total_sources", 1), 1)
                    telemetry["discovered"] = payload.get("raw_jobs", 0)
                    telemetry["sources_done"] = idx if event == "collecting_source_done" else max(idx - 1, 0)
                    telemetry["errors"] = payload.get("errors", [])
                    pct = min(25 + int((idx / tot) * 45), 70)
                    progress_bar.progress(pct, text=f"Collecting from {payload.get('source', 'source')} ({idx}/{tot})...")
                elif event == "filtering":
                    stage_state["collecting"] = "done"
                    stage_state["dedup"] = "active"
                    telemetry["discovered"] = payload.get("raw_jobs", 0)
                    progress_bar.progress(78, text="Filtering & detecting duplicates...")
                elif event == "matching":
                    stage_state["dedup"] = "done"
                    stage_state["matching"] = "active"
                    telemetry["analyzed"] = payload.get("eligible_jobs", 0)
                    progress_bar.progress(88, text="Matching jobs against your resume...")
                elif event == "ranking":
                    stage_state["matching"] = "done"
                    stage_state["ranking"] = "done"
                    telemetry["matching"] = payload.get("score_passed", 0)
                    progress_bar.progress(100, text="Final job ranking complete.")
                _draw_progress()

            _draw_progress()
            try:
                cand_run = dict(cand)
                cand_run["target_roles"] = selected_roles
                cand_run["suggested_locations"] = selected_locs
                cand_run["experience_years"] = float(chosen_exp)
                st.session_state["active_candidate"] = cand_run

                stats, _ = run_pipeline(
                    send_digest=False,
                    custom_candidate=cand_run,
                    custom_queries=selected_roles,
                    custom_locations=selected_locs,
                    freshness_hours=cfg.get("filters", {}).get("freshness_hours", 24),
                    min_match_score=40,
                    work_preferences=work_prefs,
                    progress_callback=_on_progress,
                )
                st.session_state["last_run_stats"] = stats
                if stats.get("errors"):
                    with st.expander("Source warnings / errors encountered"):
                        for err in stats["errors"]:
                            st.caption(err)
                st.success(f"Search finished: {stats.get('raw_jobs', 0)} discovered, {stats.get('score_passed', 0)} matched, {stats.get('inserted', 0)} new opportunities saved.")
            except Exception as exc:
                stage_state["collecting"] = "failed"
                _draw_progress()
                _render_empty_state(
                    "alert-circle",
                    "Something Went Wrong",
                    f"We couldn't complete your job search: {exc}. Please try again.",
                )
            finally:
                st.session_state["is_searching"] = False

    # Results Dashboard
    st.markdown("---")
    _render_results_dashboard(db, cfg, cand)


def _render_results_dashboard(db: Path, cfg: dict, cand: dict) -> None:
    st.markdown(
        """
        <h3 style="margin:0 0 0.25rem 0;color:#0F172A;">Your Matching Opportunities</h3>
        <p style="color:#64748B;font-size:0.9rem;margin:0 0 1rem 0;">Explore jobs ranked by their relevance to your resume and career preferences.</p>
        """,
        unsafe_allow_html=True,
    )

    raw_rows = [dict(r) for r in dashboard_rows(db)]
    if not raw_rows:
        _render_empty_state(
            "search",
            "No Matching Opportunities Found Yet",
            "Try adjusting your job titles, locations, or experience preferences and click Find Matching Jobs.",
        )
        return

    df = _enrich_jobs(raw_rows, cand, cfg)
    last_stats = st.session_state.get("last_run_stats") or {}

    # Summary Statistics (Actual DB & Run values)
    relevant_count = int((df["match_score"] >= 50).sum())
    new_24h_count = int((df["age_hours"] <= 24.0).sum())
    sources_count = last_stats.get("sources_attempted") or int(df["source"].nunique())

    s1, s2, s3, s4 = st.columns(4)
    s1.metric("Total Jobs Found", len(df))
    s2.metric("Relevant Matches", relevant_count)
    s3.metric("New Opportunities (24h)", new_24h_count)
    s4.metric("Sources Searched", sources_count)

    # Filtering Toolbar
    with st.expander("Search & Filter Opportunities", expanded=True):
        f1, f2, f3, f4 = st.columns([2, 1.2, 1.2, 1.2])
        search_q = f1.text_input("Search by title, company, or skill", placeholder="e.g. Python, LangChain, AI Engineer", key="res_search")
        loc_opts = sorted([x for x in df["country"].dropna().unique().tolist() if x])
        sel_loc = f2.multiselect("Location", loc_opts, placeholder="All locations", key="res_loc")
        sel_work = f3.selectbox("Work Mode", ["All", "Remote", "Hybrid", "On-site"], key="res_work")
        src_opts = ["All"] + sorted(df["source"].dropna().unique().tolist())
        sel_src = f4.selectbox("Job Source", src_opts, key="res_src")

        g1, g2, g3, g4 = st.columns([1.2, 1.2, 1.2, 1.0])
        sel_date = g1.selectbox("Date Posted", ["All Time", "Past 24 Hours", "Past 48 Hours", "Past 7 Days"], key="res_date")
        min_score = g2.slider("Minimum Relevance %", 0, 100, 40, key="res_min_score")
        sort_by = g3.selectbox("Sort By", ["Highest Relevance", "Most Recent", "Company A-Z"], key="res_sort")
        with g4:
            st.write("")
            if st.button("Clear Filters", key="res_clear", use_container_width=True):
                for k in ("res_search", "res_loc", "res_work", "res_src", "res_date", "res_min_score", "res_sort", "res_exp_match"):
                    if k in st.session_state:
                        del st.session_state[k]
                st.rerun()

        cand_exp_val = float((cand or {}).get("experience_years", 0.5))
        only_exp_match = st.checkbox(
            f"Only show jobs matching my experience (≤ {max_allowed_experience(cand_exp_val)} yrs)",
            value=True,
            key="res_exp_match",
        )

    filtered = df[df["match_score"] >= min_score].copy()
    if only_exp_match:
        filtered = filtered[filtered["exp_matches"]]
    if sel_date == "Past 24 Hours":
        filtered = filtered[filtered["age_hours"] <= 24.0]
    elif sel_date == "Past 48 Hours":
        filtered = filtered[filtered["age_hours"] <= 48.0]
    elif sel_date == "Past 7 Days":
        filtered = filtered[filtered["age_hours"] <= 168.0]

    if sel_loc:
        filtered = filtered[filtered["country"].isin(sel_loc)]
    if sel_work != "All":
        if sel_work == "Remote":
            filtered = filtered[filtered["remote_type"].fillna("").str.contains("remote", case=False)]
        elif sel_work == "Hybrid":
            filtered = filtered[filtered["remote_type"].fillna("").str.contains("hybrid", case=False)]
        else:
            filtered = filtered[~filtered["remote_type"].fillna("").str.contains("remote|hybrid", case=False)]
    if sel_src != "All":
        filtered = filtered[filtered["source"] == sel_src]
    if search_q.strip():
        q = search_q.strip().lower()
        mask = (
            filtered["title"].fillna("").str.lower().str.contains(q)
            | filtered["company"].fillna("").str.lower().str.contains(q)
            | filtered["location"].fillna("").str.lower().str.contains(q)
            | filtered["matched_skills"].fillna("").str.lower().str.contains(q)
        )
        filtered = filtered[mask]

    if sort_by == "Highest Relevance":
        filtered = filtered.sort_values(by="match_score", ascending=False)
    elif sort_by == "Most Recent":
        filtered = filtered.sort_values(by="age_hours", ascending=True)
    else:
        filtered = filtered.sort_values(by="company", ascending=True)

    st.caption(f"Showing **{len(filtered)}** opportunities")
    if filtered.empty:
        _render_empty_state(
            "search",
            "No Matching Opportunities Found Yet",
            "Try adjusting your job titles, locations, or filter criteria.",
        )
        return

    for _, row in filtered.head(25).iterrows():
        _render_job_card(row.to_dict(), db, key_prefix="res")


def _render_overview(db: Path, cfg: dict, cand: dict | None) -> None:
    st.markdown(
        """
        <div class="section-eyebrow">Dashboard</div>
        <h2 class="section-title">Welcome Back</h2>
        <p class="section-subtitle">Your next career opportunity could be one search away.</p>
        """,
        unsafe_allow_html=True,
    )

    raw_rows = [dict(r) for r in dashboard_rows(db)]
    runs = [dict(r) for r in get_collection_runs(db, limit=1)]
    df = _enrich_jobs(raw_rows, cand, cfg) if raw_rows else pd.DataFrame()

    total_jobs = len(df)
    relevant = int((df["match_score"] >= 50).sum()) if not df.empty else 0
    saved_cnt = int((df["saved"] == 1).sum()) if not df.empty else 0
    last_date = runs[0].get("finished_at") or runs[0].get("started_at") if runs else None
    if last_date:
        dt_last = parse_dt(str(last_date))
        last_date_str = dt_last.strftime("%b %d") if dt_last else str(last_date)[:10]
    else:
        last_date_str = "None"

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Discovered", total_jobs)
    k2.metric("Relevant Matches", relevant)
    k3.metric("Saved Opportunities", saved_cnt)
    k4.metric("Last Search Date", last_date_str)

    st.markdown('<div style="height:0.5rem;"></div>', unsafe_allow_html=True)
    qa1, _ = st.columns([1.3, 2.7])
    with qa1:
        if st.button("Start New Job Search", key="ov_new_search", type="primary", use_container_width=True):
            navigate_to("workspace", "Find Jobs")
            st.rerun()

    st.markdown("---")
    st.markdown("#### Recent Job Discovery")
    if df.empty:
        _render_empty_state(
            "search",
            "No Matching Opportunities Found Yet",
            "Run your first job search to populate your personal career dashboard.",
            cta_label="Start New Job Search",
            cta_key="ov_empty_cta",
            on_click=lambda: navigate_to("workspace", "Find Jobs"),
        )
    else:
        top_recent = df.sort_values(by="match_score", ascending=False).head(5)
        for _, row in top_recent.iterrows():
            _render_job_card(row.to_dict(), db, key_prefix="ov")


def _render_my_resume(cand: dict | None) -> None:
    st.markdown(
        """
        <div class="section-eyebrow">Profile</div>
        <h2 class="section-title">My Resume</h2>
        <p class="section-subtitle">Manage the active resume and extracted credentials used for job matching.</p>
        """,
        unsafe_allow_html=True,
    )
    cand = _render_resume_uploader(cand)
    if not cand:
        _render_empty_state(
            "upload",
            "Your Job Search Starts Here",
            "Upload your resume to help your AI job hunter understand your skills and experience.",
        )
        return

    st.markdown("#### Parsed Credentials")
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        render_html(
            f"""
            <div class="saas-card">
              <div style="font-weight:700;color:#0F172A;margin-bottom:0.5rem;">Candidate Details</div>
              <div style="font-size:0.875rem;color:#475569;line-height:1.7;">
                <strong>Name:</strong> {html.escape(str(cand.get('name', 'Candidate')))}<br>
                <strong>Location:</strong> {html.escape(str(cand.get('location', 'Not specified')))}<br>
                <strong>Experience:</strong> {cand.get('experience_years', 0)} years<br>
                <strong>Education:</strong> {html.escape(str(cand.get('education', {}).get('degree', 'N/A')))} ({cand.get('education', {}).get('year', '')})
              </div>
            </div>
            """
        )
    with c2:
        roles_html = "".join(f'<span class="skill-pill skill-pill-matched">{html.escape(r)}</span>' for r in cand.get("target_roles", [])[:10])
        render_html(
            f"""
            <div class="saas-card">
              <div style="font-weight:700;color:#0F172A;margin-bottom:0.5rem;">Inferred Target Roles</div>
              <div>{roles_html or '<span style="color:#64748B;font-size:0.85rem;">No target roles inferred</span>'}</div>
            </div>
            """
        )

    skills_html = "".join(f'<span class="skill-pill skill-pill-matched">{html.escape(s)}</span>' for s in cand.get("skills", []))
    render_html(
        f"""
        <div class="saas-card" style="margin-top:0.85rem;">
          <div style="font-weight:700;color:#0F172A;margin-bottom:0.5rem;">Extracted Skills ({len(cand.get('skills', []))})</div>
          <div>{skills_html or '<span style="color:#64748B;font-size:0.85rem;">No skills extracted</span>'}</div>
        </div>
        """
    )


def _render_saved_jobs(db: Path, cfg: dict, cand: dict | None) -> None:
    st.markdown(
        """
        <div class="section-eyebrow">Tracker</div>
        <h2 class="section-title">Saved Jobs & Application Tracking</h2>
        <p class="section-subtitle">Track applications across Saved, Applied, Interview, Rejected, and Offer stages.</p>
        """,
        unsafe_allow_html=True,
    )

    raw_rows = [dict(r) for r in dashboard_rows(db)]
    if not raw_rows:
        _render_empty_state(
            "bookmark",
            "Your Saved Jobs Will Appear Here",
            "Save interesting opportunities to review and apply later.",
        )
        return

    df = _enrich_jobs(raw_rows, cand, cfg)
    saved_df = df[(df["saved"] == 1) | (df["application_status"].fillna("Not Applied") != "Not Applied")]

    if saved_df.empty:
        _render_empty_state(
            "bookmark",
            "Your Saved Jobs Will Appear Here",
            "Save interesting opportunities to review and apply later.",
        )
        return

    status_filter = st.selectbox("Filter by Tracking Stage", ["All", "Saved", "Applied", "Interview", "Rejected", "Offer"])
    if status_filter == "Saved":
        saved_df = saved_df[saved_df["saved"] == 1]
    elif status_filter != "All":
        saved_df = saved_df[saved_df["application_status"] == status_filter]

    for _, row in saved_df.iterrows():
        _render_job_card(row.to_dict(), db, key_prefix="sav")


def _render_search_history(db: Path) -> None:
    st.markdown(
        """
        <div class="section-eyebrow">Telemetry</div>
        <h2 class="section-title">Search History</h2>
        <p class="section-subtitle">Actual collection runs recorded in your local SQLite database.</p>
        """,
        unsafe_allow_html=True,
    )
    runs = [dict(r) for r in get_collection_runs(db, limit=25)]
    if not runs:
        _render_empty_state(
            "clock",
            "No Search History Yet",
            "Your completed job searches and source statistics will appear here.",
        )
        return

    df_runs = pd.DataFrame(runs)
    cols = [c for c in ["id", "started_at", "finished_at", "sources_attempted", "sources_failed", "raw_jobs", "eligible_jobs", "inserted_jobs", "duplicates_removed"] if c in df_runs.columns]
    st.dataframe(df_runs[cols], hide_index=True, use_container_width=True)

    counts = get_source_counts(db)
    if counts:
        st.markdown("#### Stored Jobs by Source")
        st.dataframe(pd.DataFrame([{"Source": k, "Jobs": v} for k, v in counts.items()]), hide_index=True, use_container_width=True)


def _render_settings(cfg: dict) -> None:
    st.markdown(
        """
        <div class="section-eyebrow">Configuration</div>
        <h2 class="section-title">Settings</h2>
        <p class="section-subtitle">Active pipeline parameters loaded from config.yaml.</p>
        """,
        unsafe_allow_html=True,
    )
    f = cfg.get("filters", {})
    s1, s2, s3 = st.columns(3)
    s1.metric("Freshness Window", f"{f.get('freshness_hours', 24)} hours")
    s2.metric("Retention Policy", f"{f.get('retention_days', 3)} days")
    s3.metric("Min Match Threshold", f"{f.get('min_match_score', 50)}%")

    st.markdown("#### Enabled Job Sources")
    sources = cfg.get("sources", {})
    rows = [{"Source": k, "Enabled": bool(v.get("enabled", False))} for k, v in sources.items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)


def render_workspace_tab(db: Path, cfg: dict, tab: str) -> None:
    cand = st.session_state.get("active_candidate")
    _render_sidebar(db, cand, current=tab)

    if tab == "Overview":
        _render_overview(db, cfg, cand)
    elif tab == "Find Jobs":
        _render_find_jobs(db, cfg, cand)
    elif tab == "My Resume":
        _render_my_resume(cand)
    elif tab == "Saved Jobs":
        _render_saved_jobs(db, cfg, cand)
    elif tab == "Search History":
        _render_search_history(db)
    elif tab == "Settings":
        _render_settings(cfg)


def render_workspace(db: Path, cfg: dict) -> None:
    tab = st.session_state.get("workspace_tab", "Find Jobs")
    render_workspace_tab(db, cfg, tab)
