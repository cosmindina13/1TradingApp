"""
Generate a self-contained HTML performance dashboard from perf.db.

Usage:
    python generate_report.py

Output: report.html in the same directory. Open in browser.

This is now a thin orchestrator — all SQL queries live in
src/report_builder/data_fetcher.py, the HTML template in
src/report_builder/html_template.py, and tab renderers in
src/report_builder/renderers/.
"""
import sys
import os
import json

# Add src/ to path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(PROJECT_DIR, 'src'))

from report_builder.data_fetcher import fetch_data
from report_builder.html_template import HTML_TEMPLATE
from report_builder.renderers.sessions_tab import RENDERER_JS as SESSIONS_JS
from report_builder.renderers.session_metrics_tab import RENDERER_JS as SESSION_METRICS_JS
from report_builder.renderers.mistakes_tab import RENDERER_JS as MISTAKES_JS
from report_builder.renderers.trends_tab import RENDERER_JS as TRENDS_JS
from report_builder.renderers.utilities import RENDERER_JS as UTILITIES_JS
from report_builder.renderers.tier2_tab import render_tier2_tab


OUTPUT = os.path.join(PROJECT_DIR, 'report.html')


def build_html(sessions):
    """Assemble the full HTML report from template + renderers."""
    # Combine all renderer JS into one block
    renderers_js = "\n".join([
        SESSIONS_JS,
        SESSION_METRICS_JS,
        MISTAKES_JS,
        TRENDS_JS,
        UTILITIES_JS,
    ])

    # Inject data and renderers into template
    html = HTML_TEMPLATE.replace('__DATA__', json.dumps(sessions, default=str, indent=2))
    html = html.replace('__RENDERERS__', renderers_js)

    # Append Tier 2 HTML for each session
    tier2_html = ""
    for s in sessions:
        tier2_html += render_tier2_tab(s)
    html = html.replace('</body>', tier2_html + '</body>')

    return html


def main():
    sessions = fetch_data()
    if not sessions:
        print("❌ No data in perf.db. Run import_session.py first.")
        sys.exit(1)

    html = build_html(sessions)

    with open(OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ Generated {OUTPUT}")
    print(f"   {len(sessions)} sessions exported")
    print(f"   Open in browser to view dashboard")


if __name__ == '__main__':
    main()
