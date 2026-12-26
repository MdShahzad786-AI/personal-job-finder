"""Native Streamlit multi-page router helper for step-by-step browser Back/Forward support."""

import streamlit as st

TAB_SLUGS = {
    "Overview": "overview",
    "Find Jobs": "find-jobs",
    "My Resume": "my-resume",
    "Saved Jobs": "saved-jobs",
    "Search History": "search-history",
    "Settings": "settings",
}


def register_pages(pages: dict) -> None:
    """Store registered st.Page objects in session state for cross-module switching."""
    st.session_state["_nav_pages"] = pages


def navigate_to(view: str, tab: str = "Find Jobs") -> None:
    """Switch to a registered st.Page so browser Back/Forward history works natively."""
    pages = st.session_state.get("_nav_pages", {})
    if view == "landing":
        st.session_state["app_view"] = "landing"
        target = pages.get("landing")
    else:
        st.session_state["app_view"] = "workspace"
        st.session_state["workspace_tab"] = tab
        target = pages.get(tab) or pages.get("Find Jobs")

    if target is not None:
        st.switch_page(target)
