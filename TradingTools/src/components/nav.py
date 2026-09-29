"""
Top Navigation Bar — Shared Streamlit Component
===============================================
Renders a horizontal top menu bar that integrates INTO Streamlit's
stAppHeader, hiding the default stAppToolbar. The sidebar is kept
but repositioned below the nav with a retract button.

Usage:
    from components.nav import render_top_nav
    render_top_nav("home")   # one of: home | time_region | performance | spike
"""

# Page routing table: key -> (label, icon, streamlit page URL)
_PAGES = {
    "home":         ("Home",               "📊", "/"),
    "time_region":  ("Time Region",        "📊", "/Time_Region_Analysis"),
    "performance":  ("Performance",        "📈", "/Performance_Report"),
    "spike":        ("Spike Analysis",     "⚡", "/Spike_Analysis"),
    "cache":        ("Cache Viewer",       "💾", "/Cache_Viewer"),
    "query_lab":    ("Query Lab",          "🔬", "/Query_Lab"),
}


def render_top_nav(active_page: str = "home") -> None:
    """Inject a horizontal top menu bar that integrates into stAppHeader.

    Hides Streamlit's default stAppToolbar and stAppHeader content,
    replacing them with our custom nav. The sidebar is kept but
    repositioned below the nav with a retract button.

    Args:
        active_page: which nav item to highlight ("home" | "time_region" |
                     "performance" | "spike").
    """
    import streamlit as st

    links_html = ""
    for key, (label, icon, url) in _PAGES.items():
        cls = "tt-nav-link active" if key == active_page else "tt-nav-link"
        links_html += f'<a class="{cls}" href="{url}" target="_self">{icon} {label}</a>'

    html = f"""
    <style>
        /* ── Show Streamlit's default hamburger menu ──────────────────── */
        #MainMenu {{visibility: visible !important;}}

        /* Show the default toolbar inside stAppHeader */
        div.stAppToolbar {{display: block !important;}}

        /* Show the footer */
        footer {{visibility: visible !important;}}

        /* Position Streamlit's header container: right-aligned, fit-content width */
        header.stAppHeader {{
            padding: 0 !important;
            margin: 0 !important;
            min-height: 0 !important;
            height: auto !important;
            left: auto !important;
            right: 0px !important;
            width: fit-content !important;
        }}

        /* Position the toolbar inner container: right-aligned, fit-content width */
        header.stAppHeader > div {{
            padding: 0 !important;
            margin: 0 !important;
            width: fit-content !important;
            margin-left: auto !important;
        }}

        /* ── Our custom nav takes over the header ───────────────────── */
        .tt-topnav {{
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            right: 0 !important;
            z-index: 9999 !important;
            display: flex !important;
            align-items: center !important;
            gap: 4px !important;
            background: linear-gradient(90deg, #0e1117 0%, #161b22 100%) !important;
            border-bottom: 1px solid #2a2f3a !important;
            padding: 8px 16px !important;
            margin: 0 !important;
            box-shadow: 0 2px 8px rgba(0,0,0,0.45) !important;
            height: auto !important;
            min-height: 44px !important;
        }}

        .tt-brand {{
            font-weight: 700 !important;
            font-size: 1.05rem !important;
            color: #f0f6fc !important;
            text-decoration: none !important;
            margin-right: 18px !important;
            white-space: nowrap !important;
        }}
        .tt-brand:hover {{ color: #58a6ff !important; }}

        .tt-nav-link {{
            color: #9da7b3 !important;
            text-decoration: none !important;
            font-size: 0.95rem !important;
            font-weight: 500 !important;
            padding: 6px 14px !important;
            border-radius: 6px !important;
            white-space: nowrap !important;
            transition: background 0.15s ease, color 0.15s ease !important;
        }}
        .tt-nav-link:hover {{
            color: #f0f6fc !important;
            background: rgba(88,166,255,0.12) !important;
        }}
        .tt-nav-link.active {{
            color: #ffffff !important;
            background: rgba(88,166,255,0.22) !important;
            border: 1px solid rgba(88,166,255,0.35) !important;
        }}

        /* ── Sidebar: always visible, repositioned below nav ──────────────── */
        [data-testid="stSidebar"] {{
            position: fixed !important;
            top: 50px !important;
            left: 0 !important;
            bottom: 0 !important;
            z-index: 998 !important;
            display: block !important;
            width: 260px !important;
            max-width: 260px !important;
            overflow-y: auto !important;
        }}

        /* ── Main content: push down past the fixed nav ───────────────── */
        .stMainBlockContainer.block-container {{
            padding-top: 50px !important;
            padding-left: 300px !important;
        }}
        .stMainBlockContainer.block-container.sidebar-collapsed {{
            padding-left: 80px !important;
        }}

        /* ── Sidebar content area: add top padding so content starts below nav ── */
        [data-testid="stSidebarUserContent"] {{
            padding-top: 10px !important;
        }}

        /* ── Prevent Streamlit's data-stale dimming ──────────────────────── */
        [data-stale="true"] {{
            opacity: 1 !important;
        }}

    </style>

    <script>
    document.addEventListener('click', function(e) {{
        var btn = e.target.closest('[data-testid="stSidebarCollapseButton"]');
        if (!btn) return;
        var main = document.querySelector('.stMainBlockContainer.block-container');
        if (main) {{
            main.classList.toggle('sidebar-collapsed');
        }}
    }});
    </script>

    <div class="tt-topnav">
        <a class="tt-brand" href="/" target="_self">🦝 TradingTools</a>
        {links_html}
    </div>


    """

    st.markdown(html, unsafe_allow_html=True)
