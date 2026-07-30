import streamlit as st

_CSS = """
<style>
:root {
    --da-bg: #0f172a;
    --da-card: #1e293b;
    --da-card-border: #334155;
    --da-accent: #6366f1;
    --da-accent-soft: #818cf8;
    --da-text: #f1f5f9;
    --da-muted: #94a3b8;
    --da-success: #22c55e;
    --da-danger: #ef4444;
    --da-warning: #f59e0b;
}
.da-metric-row {
    display: flex;
    flex-wrap: wrap;
    gap: 14px;
    margin: 8px 0 20px 0;
}
.da-metric-card {
    flex: 1 1 160px;
    background: linear-gradient(145deg, var(--da-card), #16213a);
    border: 1px solid var(--da-card-border);
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.25);
    transition: transform 0.15s ease, border-color 0.15s ease;
}
.da-metric-card:hover {
    transform: translateY(-2px);
    border-color: var(--da-accent-soft);
}
.da-metric-label {
    font-size: 0.78rem;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--da-muted);
    margin-bottom: 6px;
    font-weight: 600;
}
.da-metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: var(--da-text);
    line-height: 1.1;
}
.da-metric-value.accent { color: var(--da-accent-soft); }
.da-metric-value.danger { color: var(--da-danger); }
.da-metric-value.success { color: var(--da-success); }
.da-metric-value.warning { color: var(--da-warning); }
.da-card {
    background: var(--da-card);
    border: 1px solid var(--da-card-border);
    border-radius: 14px;
    padding: 16px 18px;
    margin-bottom: 12px;
}
.da-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: capitalize;
}
.da-badge.pending  { background: rgba(245,158,11,0.15); color: var(--da-warning); }
.da-badge.calling  { background: rgba(99,102,241,0.15); color: var(--da-accent-soft); }
.da-badge.completed{ background: rgba(34,197,94,0.15);  color: var(--da-success); }
.da-badge.failed   { background: rgba(239,68,68,0.15);  color: var(--da-danger); }
.block-container { padding-top: 2rem; }
</style>
"""

# which metric labels get which accent color in the tiles
_METRIC_STYLE = {
    'CALLS FAILED': 'danger',
    'CALLS COMPLETED': 'success',
    'CALLS IN PROGRESS': 'warning',
}


def inject_theme():
    st.markdown(_CSS, unsafe_allow_html=True)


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

def mode_badge(is_auto):
    # reuses the same badge colors as status_badge - green for auto (active),
    # amber for manual (paused), instead of adding new CSS classes
    if is_auto:
        return '<span class="da-badge completed">auto-execute on</span>'
    return '<span class="da-badge pending">manual mode</span>'