import streamlit as st

# feature: dark/light theme - same class names throughout, only the CSS variable values change based on which palette is picked
_PALETTES = {
    'dark': {
        'bg': '#0f172a',
        'card': '#1e293b',
        'card_gradient_end': '#16213a',
        'card_border': '#334155',
        'text': '#f1f5f9',
        'muted': '#94a3b8',
        'shadow': 'rgba(0,0,0,0.28)',
        'input_bg': '#1e293b',
    },
    'light': {
        'bg': '#f8fafc',
        'card': '#ffffff',
        'card_gradient_end': '#f1f5f9',
        'card_border': '#e2e8f0',
        'text': '#0f172a',
        'muted': '#64748b',
        'shadow': 'rgba(15,23,42,0.08)',
        'input_bg': '#ffffff',
    },
}

def _build_css(mode):
    p = _PALETTES.get(mode, _PALETTES['dark'])
    return f"""
<style>
:root {{
    --da-bg: {p['bg']};
    --da-card: {p['card']};
    --da-card-border: {p['card_border']};
    --da-accent: #6366f1;
    --da-accent-soft: #818cf8;
    --da-text: {p['text']};
    --da-muted: {p['muted']};
    --da-shadow: {p['shadow']};
    --da-input-bg: {p['input_bg']};
    --da-success: #22c55e;
    --da-danger: #ef4444;
    --da-warning: #f59e0b;
}}
[data-testid="stAppViewContainer"],
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] span,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] li,
[data-testid="stMarkdownContainer"],
[data-testid="stChatMessageContent"],
[data-testid="stSidebar"],
[data-testid="stSidebarNav"] span,
[data-testid="stSidebarNav"] a {{
    background-color: transparent;
    color: var(--da-text) !important;
}}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{
    color: var(--da-muted) !important;
}}
[data-testid="stAppViewContainer"] {{
    background-color: var(--da-bg);
}}
[data-testid="stSidebar"] {{
    background-color: var(--da-card);
    border-right: 1px solid var(--da-card-border);
}}
[data-testid="stHeader"] {{
    background-color: transparent;
}}
.stApp {{
    background-color: var(--da-bg);
}}
/* buttons, text inputs, selectboxes, chat input - elegant, theme-matched */
.stButton button, .stDownloadButton button {{
    background-color: var(--da-card) !important;
    color: var(--da-text) !important;
    border: 1px solid var(--da-card-border) !important;
    border-radius: 10px !important;
}}
.stButton button:hover {{
    border-color: var(--da-accent-soft) !important;
    color: var(--da-accent-soft) !important;
}}
.stTextInput input, .stChatInput textarea, [data-baseweb="select"] > div {{
    background-color: var(--da-input-bg) !important;
    color: var(--da-text) !important;
    border-color: var(--da-card-border) !important;
}}

.da-metric-row {{
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin: 8px 0 20px 0;
}}
.da-metric-card {{
    flex: 1 1 160px;
    background: linear-gradient(145deg, var(--da-card), {p['card_gradient_end']});
    border: 1px solid var(--da-card-border);
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 4px 14px var(--da-shadow);
    transition: transform 0.15s ease, border-color 0.15s ease;
}}
.da-metric-card:hover {{
    transform: translateY(-2px);
    border-color: var(--da-accent-soft);
}}
.da-metric-label {{
    font-size: 0.78rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--da-muted);
    margin-bottom: 6px;
    font-weight: 600;
}}
.da-metric-value {{
    font-size: 2rem;
    font-weight: 700;
    color: var(--da-text);
    line-height: 1.1;
}}
.da-metric-value.accent {{ color: var(--da-accent-soft); }}
.da-metric-value.danger {{ color: var(--da-danger); }}
.da-metric-value.success {{ color: var(--da-success); }}
.da-metric-value.warning {{ color: var(--da-warning); }}
.da-card {{
    background: var(--da-card);
    border: 1px solid var(--da-card-border);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 12px;
}}
.da-badge {{
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: capitalize;
}}
.da-badge.pending  {{ background: rgba(245,158,11,0.15); color: var(--da-warning); }}
.da-badge.calling  {{ background: rgba(99,102,241,0.15); color: var(--da-accent-soft); }}
.da-badge.completed{{ background: rgba(34,197,94,0.15);  color: var(--da-success); }}
.da-badge.failed   {{ background: rgba(239,68,68,0.15);  color: var(--da-danger); }}
.da-badge.high    {{ background: rgba(239,68,68,0.15);   color: var(--da-danger); }}
.da-badge.medium  {{ background: rgba(245,158,11,0.15);  color: var(--da-warning); }}
.da-badge.low     {{ background: rgba(148,163,184,0.15); color: var(--da-muted); }}
.block-container {{ padding-top: 2rem; }}
</style>
"""


# which metric labels get which accent color in the tiles
_METRIC_STYLE = {
    'CALLS FAILED': 'danger',
    'CALLS COMPLETED': 'success',
    'CALLS IN PROGRESS': 'warning',
}

# feature: icons per task action, shown on the task board
_ACTION_ICONS = {
    'call': '📞',
    'email': '✉️',
    'message': '💬',
    'others': '📌',
}
def action_icon(action):
    return _ACTION_ICONS.get((action or 'others').lower(), '📌')

def theme_toggle():
    # feature: dark/light toggle, lives in the sidebar so it's visible on
    # every page. session_state keeps the choice for this browser session -
    # unlike the auto-call scheduler, theme is a per-viewer preference, not
    # something that needs to be shared/global across users
    if 'theme_mode' not in st.session_state:
        st.session_state.theme_mode = 'dark'

    is_dark = st.sidebar.toggle('Dark mode', value=(st.session_state.theme_mode == 'dark'))
    st.session_state.theme_mode = 'dark' if is_dark else 'light'
    return st.session_state.theme_mode

def inject_theme():
    mode = theme_toggle()
    st.markdown(_build_css(mode), unsafe_allow_html=True)



def metric_card_row(metrics):
    # renders a row of metric tiles from a {label: value} dict.
    # add a key to the dict passed in and a tile appears automatically
    cards_html = ""
    for label, value in metrics.items():
        style_class = _METRIC_STYLE.get(label, 'accent')
        cards_html += (
            f'<div class="da-metric-card">'
            f'<div class="da-metric-label">{label}</div>'
            f'<div class="da-metric-value {style_class}">{value}</div>'
            f'</div>'
        )
    st.markdown(f'<div class="da-metric-row">{cards_html}</div>', unsafe_allow_html=True)


def status_badge(status):
    status = (status or 'pending').lower()
    return f'<span class="da-badge {status}">{status}</span>'

_PRIORITY_DOT = {'high': '🔴', 'medium': '🟡', 'low': '🟢'}

def priority_badge(priority):
    priority = (priority or 'medium').lower()
    return f'<span class="da-badge {priority}">{priority}</span>'

def priority_dot(priority):
    return _PRIORITY_DOT.get((priority or 'medium').lower(), '🟡')

def mode_badge(is_auto):
    # reuses the same badge colors as status_badge - green for auto (active),
    # amber for manual (paused), instead of adding new CSS classes
    if is_auto:
        return '<span class="da-badge completed">auto-execute on</span>'
    return '<span class="da-badge pending">manual mode</span>'