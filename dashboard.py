"""Entry point for Personal AI Job Hunter (Streamlit SaaS Application)."""

import streamlit as st

from jobhunter.config import database_path, load_candidate, load_config
from jobhunter.db import init_db, cleanup_old_jobs, get_source_counts
from ui.styles import inject_design_system
from ui.landing import render_landing_page
from ui.workspace import render_workspace


def _init_session_state() -> None:
    if "app_view" not in st.session_state:
        st.session_state["app_view"] = "landing"
    if "workspace_tab" not in st.session_state:
        st.session_state["workspace_tab"] = "Find Jobs"
    if "active_candidate" not in st.session_state:
        cand = load_candidate()
        st.session_state["active_candidate"] = cand
        st.session_state["resume_meta"] = {
            "name": "Mohammed_Shahzad_Resume.pdf (Default Profile)",
            "size": "Built-in",
        }
    if "custom_roles" not in st.session_state:
        st.session_state["custom_roles"] = []
    if "custom_locs" not in st.session_state:
        st.session_state["custom_locs"] = []
    if "is_searching" not in st.session_state:
        st.session_state["is_searching"] = False


def main() -> None:
    view = st.session_state.get("app_view", "landing")
    st.set_page_config(
        page_title="Personal AI Job Hunter",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="collapsed" if view == "landing" else "expanded",
    )

    inject_design_system()

    db = database_path()
    init_db(db)
    cfg = load_config()
    retention_days = cfg.get("filters", {}).get("retention_days", 3)
    cleanup_old_jobs(db, days=retention_days)

    _init_session_state()

    if st.session_state["app_view"] == "landing":
        source_counts = get_source_counts(db)
        render_landing_page(cfg, source_counts)
    else:
        render_workspace(db, cfg)


if __name__ == "__main__":
    main()
