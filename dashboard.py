"""Entry point for Personal AI Job Hunter (Streamlit SaaS Application)."""

import importlib
import streamlit as st

from jobhunter.config import database_path, load_candidate, load_config
from jobhunter.db import init_db, cleanup_old_jobs, get_source_counts
from ui.styles import inject_design_system
from ui.landing import render_landing_page
import ui.workspace as _ws_mod
from ui.navigation import TAB_SLUGS, register_pages

if not hasattr(_ws_mod, "render_workspace_tab"):
    _ws_mod = importlib.reload(_ws_mod)
render_workspace_tab = getattr(_ws_mod, "render_workspace_tab", None) or (
    lambda db, cfg, tab: _ws_mod.render_workspace(db, cfg)
)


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
    st.set_page_config(
        page_title="Personal AI Job Hunter",
        page_icon="🎯",
        layout="wide",
        initial_sidebar_state="auto",
    )

    inject_design_system()

    db = database_path()
    init_db(db)
    cfg = load_config()
    retention_days = cfg.get("filters", {}).get("retention_days", 3)
    cleanup_old_jobs(db, days=retention_days)

    _init_session_state()

    def page_landing() -> None:
        st.session_state["app_view"] = "landing"
        source_counts = get_source_counts(db)
        render_landing_page(cfg, source_counts)

    def _make_workspace_page(tab_name: str):
        def _page() -> None:
            st.session_state["app_view"] = "workspace"
            st.session_state["workspace_tab"] = tab_name
            render_workspace_tab(db, cfg, tab_name)
        return _page

    pages = {
        "landing": st.Page(page_landing, title="Personal AI Job Hunter", url_path="", default=True),
    }
    for tab_name, slug in TAB_SLUGS.items():
        pages[tab_name] = st.Page(
            _make_workspace_page(tab_name),
            title=f"{tab_name} — Personal AI Job Hunter",
            url_path=slug,
        )

    register_pages(pages)
    pg = st.navigation(list(pages.values()), position="hidden")
    pg.run()


if __name__ == "__main__":
    main()
