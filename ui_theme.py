import streamlit as st

# feature: dark/light theme - same class names throughout, only the CSS variable values change based on which palette is picked
# Every colour below becomes a CSS variable named --da-<key> (underscores turn into hyphens),
# e.g. 'surface_alt' -> var(--da-surface-alt). Change a colour here and the whole app follows.
_PALETTES = {
    'dark': {
        'bg': '#0a0f1e',
        'surface': '#111a2e',
        'surface_alt': '#18233a',
        'border': '#26324d',
        'text': '#e8edf7',
        'muted': '#93a0ba',
        'accent': '#6366f1',
        'accent_text': '#a5b4fc',
        'accent_bg': 'rgba(99,102,241,0.16)',
        'success': '#4ade80',
        'success_bg': 'rgba(34,197,94,0.15)',
        'warning': '#fbbf24',
        'warning_bg': 'rgba(245,158,11,0.15)',
        'danger': '#f87171',
        'danger_bg': 'rgba(239,68,68,0.15)',
        'neutral_bg': 'rgba(148,163,184,0.16)',
        'toggle_off': '#44526f',
        'gradient': 'linear-gradient(135deg,#6366f1 0%,#8b5cf6 55%,#a855f7 100%)',
        'gradient_text': 'linear-gradient(90deg,#f4f7ff 0%,#a5b4fc 55%,#7dd3fc 100%)',
        'glow': 'rgba(99,102,241,0.45)',
        'glow_a': 'rgba(99,102,241,0.20)',
        'glow_b': 'rgba(168,85,247,0.12)',
        'header_bg': 'rgba(10,15,30,0.72)',
        'chart_filter': 'invert(1) hue-rotate(180deg)',
        'chart_blend': 'screen',
        'shadow': '0 1px 2px rgba(0,0,0,0.35), 0 10px 28px rgba(0,0,0,0.28)',
    },
    'light': {
        'bg': '#f4f6fb',
        'surface': '#ffffff',
        'surface_alt': '#f1f4f9',
        'border': '#dfe5ef',
        'text': '#0f1a2e',
        'muted': '#5b6985',
        'accent': '#4f46e5',
        'accent_text': '#4338ca',
        'accent_bg': 'rgba(79,70,229,0.10)',
        'success': '#15803d',
        'success_bg': 'rgba(22,163,74,0.12)',
        'warning': '#b45309',
        'warning_bg': 'rgba(217,119,6,0.13)',
        'danger': '#b91c1c',
        'danger_bg': 'rgba(220,38,38,0.10)',
        'neutral_bg': 'rgba(100,116,139,0.14)',
        'toggle_off': '#c3ccda',
        'gradient': 'linear-gradient(135deg,#4f46e5 0%,#7c3aed 60%,#9333ea 100%)',
        'gradient_text': 'linear-gradient(90deg,#0f1a2e 0%,#4338ca 55%,#0284c7 100%)',
        'glow': 'rgba(79,70,229,0.30)',
        'glow_a': 'rgba(99,102,241,0.14)',
        'glow_b': 'rgba(14,165,233,0.10)',
        'header_bg': 'rgba(244,246,251,0.78)',
        'chart_filter': 'none',
        'chart_blend': 'normal',
        'shadow': '0 1px 2px rgba(15,26,46,0.06), 0 8px 24px rgba(15,26,46,0.07)',
    },
}

# The stylesheet itself. It only uses var(--da-...) so it never changes between modes.
# (Plain string, not an f-string, so CSS braces need no doubling.)
_BASE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Poppins:wght@600;700;800&display=swap');

/* ---------- animations ---------- */
@keyframes da-fade-up { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: none; } }
@keyframes da-pulse {
    0%   { box-shadow: 0 0 0 0 var(--da-accent); }
    70%  { box-shadow: 0 0 0 7px transparent; }
    100% { box-shadow: 0 0 0 0 transparent; }
}
@property --n { syntax: '<integer>'; inherits: false; initial-value: 0; }
@keyframes da-count { from { --n: 0; } }

/* ---------- page + typography ---------- */
.stApp {
    background:
        radial-gradient(900px 520px at 88% -8%, var(--da-glow-a), transparent 62%),
        radial-gradient(760px 480px at -6% 6%, var(--da-glow-b), transparent 62%),
        var(--da-bg) !important;
    background-attachment: fixed !important;
}
[data-testid="stAppViewContainer"], [data-testid="stMain"] { background: transparent !important; }
.stApp, .stApp p, .stApp li, .stApp label, .stApp button, .stApp input, .stApp textarea {
    font-family: 'Inter', -apple-system, 'Segoe UI', Roboto, sans-serif;
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
    font-family: 'Poppins', 'Inter', sans-serif;
    color: var(--da-text) !important;
    font-weight: 700;
    letter-spacing: -0.02em;
}
/* page titles get the gradient text */
.stApp h1 {
    font-size: 2.2rem;
    background: var(--da-gradient-text);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
}
/* section headings get a small accent bar */
[data-testid="stHeading"] h2, [data-testid="stHeading"] h3 { position: relative; padding-left: 14px; }
[data-testid="stHeading"] h2::before, [data-testid="stHeading"] h3::before {
    content: ''; position: absolute; left: 0; top: 18%; height: 64%; width: 4px;
    border-radius: 4px; background: var(--da-gradient);
}
.stApp p, .stApp li, .stApp label,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] *,
[data-testid="stChatMessageContent"], [data-testid="stRadio"] label * {
    color: var(--da-text) !important;
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * { color: var(--da-muted) !important; }
[data-testid="stMainBlockContainer"], .block-container {
    max-width: 1120px;
    padding-top: 3.5rem;
    padding-bottom: 6rem;
}
/* entrance animations: 'backwards' (not 'both') so the hover lift still works after they finish.
   They are NOT put on the main container - an animated container would hide the fixed moon button under the header. */
.da-hero, .da-metric-card, [data-testid="stExpander"] { animation: da-fade-up 0.45s ease backwards; }
.da-metric-card:nth-child(2) { animation-delay: 0.06s; }
.da-metric-card:nth-child(3) { animation-delay: 0.12s; }
.da-metric-card:nth-child(4) { animation-delay: 0.18s; }
@media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
hr { border-color: var(--da-border) !important; opacity: 1 !important; }
a { color: var(--da-accent-text) !important; }

/* ---------- top bar: glass header, hidden Deploy/menu, moon/sun button ---------- */
[data-testid="stHeader"] {
    background-color: var(--da-header-bg) !important;
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border-bottom: 1px solid var(--da-border);
}
[data-testid="stHeader"] * { color: var(--da-muted) !important; }
[data-testid="stDecoration"] { display: none; }
/* delete the next line if you want Streamlit's Deploy button and menu back */
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"] { display: none !important; }

.st-key-theme_btn { position: fixed; top: 0.6rem; right: 1.4rem; z-index: 1000001; width: auto !important; }
.stApp .st-key-theme_btn button {
    width: 42px; height: 42px; min-height: 42px; padding: 0 !important;
    border-radius: 50% !important;
    background: var(--da-surface) !important;
    border: 1px solid var(--da-border) !important;
    box-shadow: var(--da-shadow);
    display: flex; align-items: center; justify-content: center;
}
.stApp .st-key-theme_btn button p { display: none; }
.stApp .st-key-theme_btn button span { font-size: 1.3rem; color: var(--da-accent-text) !important; display: inline-block; transition: transform 0.35s ease; }
.stApp .st-key-theme_btn button:hover {
    background: var(--da-surface) !important;
    border-color: var(--da-accent) !important;
    box-shadow: 0 0 0 4px var(--da-accent-bg), 0 8px 24px var(--da-glow);
    transform: scale(1.06);
}
.stApp .st-key-theme_btn button:hover span { transform: rotate(-25deg) scale(1.1); }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"], [data-testid="stSidebar"] > div {
    background-color: var(--da-surface) !important;
    border-right: 1px solid var(--da-border);
}
[data-testid="stSidebar"] * { color: var(--da-text); }
/* brand at the top of the sidebar */
[data-testid="stSidebarHeader"] { display: flex; align-items: center; gap: 10px; padding: 1.4rem 1rem 0.6rem 1.2rem; }
[data-testid="stSidebarHeader"]::before {
    order: 1;
    content: '\\1F916'; display: flex; align-items: center; justify-content: center;
    width: 38px; height: 38px; border-radius: 12px; font-size: 1.2rem;
    background: var(--da-gradient); box-shadow: 0 6px 18px var(--da-glow);
}
[data-testid="stSidebarHeader"]::after {
    order: 2;
    content: 'Proxy'; font-family: 'Poppins', sans-serif; font-weight: 800; font-size: 1.45rem;
    letter-spacing: -0.02em;
    background: var(--da-gradient-text); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
/* Streamlit's own collapse arrow goes to the far right */
[data-testid="stSidebarHeader"] > * { order: 3; margin-left: auto; }
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNavLink"] {
    border-radius: 4px 12px 12px 4px;
    border-left: 3px solid transparent;
    margin: 3px 10px 3px 0;
    padding: 9px 14px;
    font-weight: 500;
    transition: background-color 0.2s ease, transform 0.2s ease, border-color 0.2s ease;
}
[data-testid="stSidebarNav"] a:hover, [data-testid="stSidebarNavLink"]:hover {
    background-color: var(--da-surface-alt) !important;
    transform: translateX(4px);
}
[data-testid="stSidebarNav"] a[aria-current="page"], [data-testid="stSidebarNavLink"][aria-current="page"] {
    background: linear-gradient(90deg, var(--da-accent-bg), transparent) !important;
    border-left-color: var(--da-accent);
}
[data-testid="stSidebarNav"] a[aria-current="page"] *, [data-testid="stSidebarNavLink"][aria-current="page"] * {
    color: var(--da-accent-text) !important;
    font-weight: 600;
}

/* ---------- buttons: outlined, fill with the gradient on hover ---------- */
.stButton button, .stDownloadButton button {
    background-color: var(--da-surface) !important;
    color: var(--da-text) !important;
    border: 1px solid var(--da-border) !important;
    border-radius: 12px !important;
    font-weight: 600;
    padding: 0.5rem 1.1rem;
    box-shadow: 0 1px 2px rgba(0,0,0,0.05);
    transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.stButton button p, .stDownloadButton button p { color: inherit !important; }
.stApp .stButton button:hover, .stApp .stDownloadButton button:hover {
    background: var(--da-gradient) !important;
    border-color: transparent !important;
    color: #ffffff !important;
    transform: translateY(-2px);
    box-shadow: 0 10px 24px var(--da-glow);
}
.stApp .stButton button:hover p, .stApp .stButton button:hover span { color: #ffffff !important; }
.stApp .stButton button:active { transform: translateY(0) scale(0.98); }
.stButton button:focus-visible { outline: 2px solid var(--da-accent) !important; outline-offset: 2px; }

/* ---------- inputs ---------- */
/* the first selector in each pair is for current Streamlit, the data-baseweb ones for older versions */
[data-testid="stTextInput"] div:has(> input), [data-testid="stSelectbox"] div:has(> input),
[data-testid="stTextArea"] div:has(> textarea),
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div {
    background-color: var(--da-surface) !important;
    border-color: var(--da-border) !important;
    border-radius: 12px !important;
    transition: border-color 0.18s ease, box-shadow 0.18s ease;
}
[data-testid="stTextInput"] div:has(> input):hover, [data-testid="stSelectbox"] div:has(> input):hover { border-color: var(--da-accent) !important; }
.stTextInput input, .stTextArea textarea, .stChatInput textarea,
[data-testid="stSelectbox"] input, [data-baseweb="select"] * {
    color: var(--da-text) !important;
    -webkit-text-fill-color: var(--da-text);
}
.stTextInput input::placeholder, .stChatInput textarea::placeholder { color: var(--da-muted) !important; opacity: 1; -webkit-text-fill-color: var(--da-muted); }
[data-testid="stTextInput"] div:has(> input):focus-within, [data-testid="stSelectbox"] div:has(> input):focus-within,
[data-baseweb="input"]:focus-within, [data-baseweb="select"] > div:focus-within {
    border-color: var(--da-accent) !important;
    box-shadow: 0 0 0 4px var(--da-accent-bg) !important;
}
[data-testid="stSelectbox"] svg, [data-baseweb="select"] svg { fill: var(--da-muted) !important; color: var(--da-muted) !important; }
/* dropdown lists open in a layer outside the page, so style them explicitly */
[data-testid="stSelectboxVirtualDropdown"], [data-baseweb="popover"] > div, [data-baseweb="menu"] {
    background-color: var(--da-surface) !important;
    border: 1px solid var(--da-border);
    border-radius: 12px !important;
    box-shadow: var(--da-shadow) !important;
}
[role="listbox"] [role="option"], [role="listbox"] [role="option"] * { color: var(--da-text) !important; }
[role="listbox"] [role="option"] > div { background-color: transparent !important; border-radius: 8px; }
[role="listbox"] [role="option"]:hover > div,
[role="listbox"] [role="option"][aria-selected="true"] > div { background-color: var(--da-accent-bg) !important; }
[data-baseweb="menu"] li { background-color: transparent !important; color: var(--da-text) !important; }
[data-baseweb="menu"] li:hover { background-color: var(--da-accent-bg) !important; }

/* ---------- toggle switches (track is the 2nd child of the label) ---------- */
label:has(input[role="switch"]) > div:nth-child(2) { background-color: var(--da-toggle-off) !important; transition: background-color 0.2s ease; }
label:has(input[role="switch"]:checked) > div:nth-child(2) { background: var(--da-gradient) !important; }

/* ---------- radio buttons ---------- */
[data-testid="stRadioOption"] > div > div:first-child {
    background-color: var(--da-surface) !important;
    border: 1px solid var(--da-muted) !important;
}
[data-testid="stRadioOption"]:has(input:checked) > div > div:first-child {
    background-color: var(--da-accent) !important;
    border-color: var(--da-accent) !important;
}

/* ---------- expanders (task board rows) ---------- */
[data-testid="stExpander"] details {
    background-color: var(--da-surface) !important;
    border: 1px solid var(--da-border) !important;
    border-radius: 16px !important;
    box-shadow: var(--da-shadow);
    overflow: hidden;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
[data-testid="stExpander"] details:hover { border-color: var(--da-accent) !important; }
[data-testid="stExpander"] details:not([open]):hover {
    transform: translateY(-3px);
    box-shadow: 0 14px 34px var(--da-glow);
}
[data-testid="stExpander"] details[open] { border-color: var(--da-accent) !important; }
[data-testid="stExpander"] summary {
    background-color: transparent !important;
    padding: 0.9rem 1.1rem !important;
    font-weight: 600;
}
[data-testid="stExpander"] summary:hover { background-color: var(--da-surface-alt) !important; }
[data-testid="stExpander"] summary *, [data-testid="stExpander"] summary svg {
    color: var(--da-text) !important;
    fill: var(--da-text) !important;
}
[data-testid="stExpanderDetails"] {
    border-top: 1px solid var(--da-border);
    padding: 1rem 1.2rem 1.3rem 1.2rem;
}
/* transcripts */
[data-testid="stText"] {
    background-color: var(--da-surface-alt);
    border: 1px solid var(--da-border);
    border-left: 4px solid var(--da-accent);
    border-radius: 12px;
    padding: 14px 16px;
    color: var(--da-text) !important;
    line-height: 1.7;
}
[data-testid="stText"] * { color: var(--da-text) !important; font-family: 'Inter', sans-serif !important; }

/* ---------- chat ---------- */
[data-testid="stChatMessage"] {
    background-color: var(--da-surface) !important;
    border: 1px solid var(--da-border);
    border-radius: 16px;
    padding: 14px 16px;
    margin-bottom: 12px;
    box-shadow: var(--da-shadow);
    animation: da-fade-up 0.35s ease both;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(135deg, var(--da-accent-bg), transparent 70%), var(--da-surface) !important;
    border-color: var(--da-accent);
}
[data-testid="stBottom"], [data-testid="stBottom"] > div { background: transparent !important; }
[data-testid="stBottom"] { background: linear-gradient(to top, var(--da-bg) 55%, transparent) !important; }
[data-testid="stChatInput"], [data-testid="stChatInput"] > div {
    background-color: var(--da-surface) !important;
    border-color: var(--da-border) !important;
    border-radius: 16px !important;
}
[data-testid="stChatInput"] > div { transition: border-color 0.18s ease, box-shadow 0.18s ease; }
[data-testid="stChatInput"] > div:focus-within { border-color: var(--da-accent) !important; box-shadow: 0 0 0 4px var(--da-accent-bg); }
[data-testid="stChatInput"] textarea { background-color: transparent !important; }
[data-testid="stChatInputSubmitButton"] { background: var(--da-gradient) !important; border-radius: 10px !important; }
[data-testid="stChatInputSubmitButton"] svg { color: #ffffff !important; fill: #ffffff !important; }
[data-testid="stAudioInput"] > div:last-child { background-color: var(--da-surface) !important; border: 1px solid var(--da-border); border-radius: 14px; }
[data-testid="stAudioInputWaveformTimeCode"] { background-color: transparent !important; color: var(--da-muted) !important; }
[data-testid="stAudioInputActionButton"] svg { color: var(--da-muted) !important; fill: var(--da-muted) !important; }

/* ---------- alerts + charts ---------- */
[data-testid="stAlert"] { background-color: transparent !important; border: none !important; }
[data-testid="stAlertContainer"] {
    background-color: var(--da-accent-bg) !important;
    border: 1px solid var(--da-border);
    border-radius: 14px;
}
[data-testid="stAlert"] * { color: var(--da-text) !important; }
/* charts are drawn on a white canvas; in dark mode the filter flips it to the dark surface colour */
[data-testid="stVegaLiteChart"] {
    background-color: var(--da-surface);
    border: 1px solid var(--da-border);
    border-radius: 16px;
    overflow: hidden;
    isolation: isolate;
    box-shadow: var(--da-shadow);
}
[data-testid="stVegaLiteChart"] svg.marks, [data-testid="stVegaLiteChart"] canvas {
    filter: var(--da-chart-filter);
    mix-blend-mode: var(--da-chart-blend);
}

/* ---------- page header (hero) ---------- */
.da-hero { position: relative; padding: 2px 0 24px 0; margin-bottom: 22px; border-bottom: 1px solid var(--da-border); }
.stApp .da-hero-tag {
    display: inline-block; padding: 5px 13px; border-radius: 8px;
    background: var(--da-gradient); box-shadow: 0 6px 18px var(--da-glow);
    color: #ffffff !important; -webkit-text-fill-color: #ffffff;
    font-size: 0.7rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase;
}
.stApp .da-hero-title {
    font-family: 'Poppins', 'Inter', sans-serif;
    font-size: 2.7rem; font-weight: 800; letter-spacing: -0.03em; line-height: 1.12;
    margin: 16px 0 8px 0; padding: 0;
    background: var(--da-gradient-text); -webkit-background-clip: text; background-clip: text; -webkit-text-fill-color: transparent;
}
.stApp .da-hero-sub { color: var(--da-muted) !important; font-size: 1.05rem; margin: 0; max-width: 62ch; }
.da-hero-chips { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }
.stApp .da-chip {
    padding: 5px 13px; border-radius: 999px; font-size: 0.78rem; font-weight: 600;
    border: 1px solid var(--da-border); background: var(--da-surface); color: var(--da-text) !important;
    transition: border-color 0.18s ease, transform 0.18s ease;
}
.stApp .da-chip:hover { border-color: var(--da-accent); transform: translateY(-1px); }

/* ---------- dashboard tiles ---------- */
.da-metric-row { display: flex; flex-wrap: wrap; gap: 16px; margin: 10px 0 26px 0; }
.da-metric-card {
    flex: 1 1 170px;
    background: linear-gradient(160deg, var(--da-surface), var(--da-surface-alt));
    border: 1px solid var(--da-border);
    border-radius: 18px;
    padding: 20px 22px;
    box-shadow: var(--da-shadow);
    position: relative;
    overflow: hidden;
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.da-metric-card::before {
    content: ''; position: absolute; left: 0; top: 0; bottom: 0; width: 4px;
    background: var(--da-accent);
}
.da-metric-card::after {
    content: ''; position: absolute; right: -40px; top: -40px; width: 120px; height: 120px; border-radius: 50%;
    background: radial-gradient(circle, var(--da-glow-a), transparent 70%); pointer-events: none;
}
.da-metric-card:hover { transform: translateY(-4px); border-color: var(--da-accent); box-shadow: 0 16px 38px var(--da-glow); }
.stApp .da-metric-label {
    font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase;
    color: var(--da-muted) !important; margin-bottom: 8px; font-weight: 600;
}
.stApp .da-metric-value { font-family: 'Poppins', sans-serif; font-size: 2.3rem; font-weight: 700; line-height: 1.1; color: var(--da-text) !important; }
.stApp .da-metric-value.accent  { color: var(--da-accent-text) !important; }
.stApp .da-metric-value.success { color: var(--da-success) !important; }
.stApp .da-metric-value.warning { color: var(--da-warning) !important; }
.stApp .da-metric-value.danger  { color: var(--da-danger) !important; }
.da-metric-card:has(.success)::before { background: var(--da-success); }
.da-metric-card:has(.warning)::before { background: var(--da-warning); }
.da-metric-card:has(.danger)::before  { background: var(--da-danger); }
/* numbers count up from 0 when the tiles appear (falls back to a plain number in old browsers) */
.da-metric-value.da-count { counter-reset: da-num var(--n); animation: da-count 1.1s ease-out; }
.da-metric-value.da-count::after { content: counter(da-num); }
.da-sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); }

.da-card {
    background: var(--da-surface);
    border: 1px solid var(--da-border);
    border-radius: 16px;
    padding: 16px 18px;
    margin-bottom: 12px;
    box-shadow: var(--da-shadow);
}

/* ---------- status + priority badges (the dot pulses while a call is live) ---------- */
.stApp .da-badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.01em;
    text-transform: capitalize;
}
.stApp .da-badge::before {
    content: ''; display: inline-block; width: 6px; height: 6px; border-radius: 50%;
    background: currentColor; margin-right: 7px; position: relative; top: -1px;
}
.stApp .da-badge.calling::before { animation: da-pulse 1.4s ease-in-out infinite; }
.stApp .da-badge.pending   { background: var(--da-warning-bg); color: var(--da-warning) !important; }
.stApp .da-badge.calling   { background: var(--da-accent-bg);  color: var(--da-accent-text) !important; }
.stApp .da-badge.completed { background: var(--da-success-bg); color: var(--da-success) !important; }
.stApp .da-badge.failed    { background: var(--da-danger-bg);  color: var(--da-danger) !important; }
.stApp .da-badge.high      { background: var(--da-danger-bg);  color: var(--da-danger) !important; }
.stApp .da-badge.medium    { background: var(--da-warning-bg); color: var(--da-warning) !important; }
.stApp .da-badge.low       { background: var(--da-neutral-bg); color: var(--da-muted) !important; }

/* smooth colour change when switching theme */
.stApp, [data-testid="stSidebar"], [data-testid="stHeader"], [data-testid="stChatMessage"],
.da-metric-card, .da-chip, [data-testid="stText"] {
    transition-property: background-color, border-color, color, box-shadow, transform;
    transition-duration: 0.3s;
}

/* ---------- scrollbars ---------- */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-thumb { background: var(--da-border); border-radius: 8px; }
::-webkit-scrollbar-thumb:hover { background: var(--da-accent); }
::-webkit-scrollbar-track { background: transparent; }
</style>
"""

def _build_css(mode):
    p = _PALETTES.get(mode, _PALETTES['dark'])
    variables = ';'.join(f"--da-{key.replace('_', '-')}:{value}" for key, value in p.items())
    return f"{_BASE_CSS}<style>:root{{{variables};color-scheme:{mode if mode in _PALETTES else 'dark'}}}</style>"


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

def _flip_theme():
    st.session_state.theme_mode = 'light' if st.session_state.get('theme_mode', 'dark') == 'dark' else 'dark'

def theme_toggle():
    # feature: dark/light toggle - a round moon/sun button fixed in the top-right corner (styled by
    # .st-key-theme_btn in the CSS). session_state keeps the choice for this browser session and
    # on_click flips it, so the page re-renders in the new theme straight away.
    if 'theme_mode' not in st.session_state:
        st.session_state.theme_mode = 'dark'
    is_dark = st.session_state.theme_mode == 'dark'
    st.button(
        '', key='theme_btn', on_click=_flip_theme,
        icon=':material/dark_mode:' if is_dark else ':material/light_mode:',
        help='Switch to light mode' if is_dark else 'Switch to dark mode',
    )
    return st.session_state.theme_mode

def inject_theme():
    mode = theme_toggle()
    st.markdown(_build_css(mode), unsafe_allow_html=True)



def page_header(title, subtitle='', tag='', chips=None):
    # optional hero block for the top of a page, e.g.
    #   page_header('Execute Calls', 'Run, track and review your AI calls', tag='Calls', chips=['Live status', 'Transcripts'])
    tag_html = f'<span class="da-hero-tag">{tag}</span>' if tag else ''
    sub_html = f'<p class="da-hero-sub">{subtitle}</p>' if subtitle else ''
    chips_html = ''.join(f'<span class="da-chip">{c}</span>' for c in (chips or []))
    chips_html = f'<div class="da-hero-chips">{chips_html}</div>' if chips_html else ''
    st.markdown(
        f'<div class="da-hero">{tag_html}<div class="da-hero-title">{title}</div>{sub_html}{chips_html}</div>',
        unsafe_allow_html=True,
    )


def metric_card_row(metrics):
    # renders a row of metric tiles from a {label: value} dict.
    # add a key to the dict passed in and a tile appears automatically
    cards_html = ""
    for label, value in metrics.items():
        style_class = _METRIC_STYLE.get(label, 'accent')
        # whole numbers animate counting up from 0 (CSS counter); anything else is shown as plain text
        if isinstance(value, int) and not isinstance(value, bool):
            value_html = (f'<div class="da-metric-value {style_class} da-count" style="--n:{value}">'
                          f'<span class="da-sr">{value}</span></div>')
        else:
            value_html = f'<div class="da-metric-value {style_class}">{value}</div>'
        cards_html += (
            f'<div class="da-metric-card">'
            f'<div class="da-metric-label">{label}</div>'
            f'{value_html}'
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