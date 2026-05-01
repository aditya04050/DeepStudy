"""
DeepStudy — AI-Powered Deep Study Resource Generator.
Zero setup. No API keys. No sign-in. Just enter a topic and start learning.
"""

import re
import streamlit as st
from providers import FreeAIProvider
from merger import merge_contents
from sheet_renderer import render_sheet_to_image

# ──────────────────────────── Page Config ────────────────────────────
st.set_page_config(
    page_title="DeepStudy",
    page_icon="◆",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────── Custom CSS ─────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700;800;900&family=Inter:wght@300;400;500;600;700&display=swap');

:root {
    --cream: #FAF8F5;
    --cream-dark: #F0EBE3;
    --warm-white: #FFFFFF;
    --text: #2D2A26;
    --text-light: #8A8580;
    --text-mid: #5C5854;
    --accent: #9B7B5E;
    --accent-light: #C4A882;
    --accent-dark: #7A5F45;
    --border: #E5DED5;
    --border-light: #EDE8E1;
    --success: #5C8A5E;
    --code-bg: #F5EFE6;
}

* { font-family: 'Inter', sans-serif !important; }
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2.5rem; max-width: 960px; }

h1, h2, h3 { font-family: 'Playfair Display', serif !important; color: var(--text) !important; }

/* ── Hero ── */
.hero {
    text-align: center;
    margin-bottom: 2.5rem;
    padding: 0 1rem;
}
.hero-title {
    font-family: 'Playfair Display', serif !important;
    font-size: 3rem;
    font-weight: 800;
    color: var(--text);
    margin-bottom: 0.6rem;
    letter-spacing: -0.5px;
    line-height: 1.1;
}
.hero-accent {
    display: inline-block;
    width: 40px;
    height: 3px;
    background: var(--accent);
    margin-bottom: 1rem;
    border-radius: 2px;
}
.hero-sub {
    color: var(--text-light);
    font-size: 1rem;
    line-height: 1.7;
    max-width: 560px;
    margin: 0 auto 1.2rem;
    font-weight: 400;
}
.hero-tags {
    display: flex;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
}
.hero-tags span {
    font-size: 0.75rem;
    font-weight: 600;
    padding: 4px 14px;
    border-radius: 100px;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.tag-free { color: var(--success); border: 1.5px solid var(--success); background: rgba(92, 138, 94, 0.06); }
.tag-open { color: var(--accent); border: 1.5px solid var(--accent); background: rgba(155, 123, 94, 0.06); }
.tag-ai { color: var(--text-mid); border: 1.5px solid var(--border); background: rgba(0,0,0,0.02); }

/* ── Cards ── */
.card {
    background: var(--warm-white);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 1.6rem;
    margin-bottom: 0.8rem;
    transition: all 0.25s ease;
}
.card:hover {
    border-color: var(--accent-light);
    box-shadow: 0 2px 16px rgba(155, 123, 94, 0.08);
}
.card-label {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: var(--accent);
    margin-bottom: 0.4rem;
}
.card h4 {
    font-family: 'Playfair Display', serif !important;
    color: var(--text);
    margin: 0 0 0.5rem 0;
    font-weight: 700;
    font-size: 1.1rem;
}
.card p {
    color: var(--text-light);
    margin: 0;
    font-size: 0.88rem;
    line-height: 1.6;
}

/* ── Feature cards ── */
.feature-card {
    background: var(--warm-white);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 2rem 1.5rem;
    text-align: center;
    min-height: 210px;
    transition: all 0.25s ease;
}
.feature-card:hover {
    border-color: var(--accent-light);
    box-shadow: 0 4px 20px rgba(155, 123, 94, 0.08);
    transform: translateY(-3px);
}
.feature-icon {
    width: 44px;
    height: 44px;
    border-radius: 10px;
    background: var(--cream-dark);
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto 1rem;
    font-size: 1.1rem;
    color: var(--accent-dark);
    font-weight: 700;
    border: 1px solid var(--border);
}
.feature-card h4 {
    font-family: 'Playfair Display', serif !important;
    color: var(--text);
    font-size: 1.05rem;
    font-weight: 700;
    margin: 0 0 0.5rem;
}
.feature-card p {
    color: var(--text-light);
    font-size: 0.85rem;
    line-height: 1.6;
    margin: 0;
}

/* ── Buttons ── */
.stButton > button {
    background: var(--accent) !important;
    color: white !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 2rem !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    transition: all 0.25s ease !important;
    letter-spacing: 0.3px !important;
}
.stButton > button:hover {
    background: var(--accent-dark) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 16px rgba(155, 123, 94, 0.25) !important;
}
.stDownloadButton > button {
    background: var(--warm-white) !important;
    color: var(--text) !important;
    border: 1.5px solid var(--border) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    transition: all 0.25s ease !important;
}
.stDownloadButton > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent-dark) !important;
    box-shadow: 0 2px 12px rgba(155, 123, 94, 0.12) !important;
}

/* ── Day pill tracker ── */
.pill {
    display: inline-block;
    background: var(--warm-white);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px 14px;
    margin: 3px;
    color: var(--text-light);
    font-size: 0.8rem;
    font-weight: 500;
}
.pill-done {
    border-color: var(--success) !important;
    color: var(--success) !important;
    background: rgba(92, 138, 94, 0.05) !important;
    font-weight: 600 !important;
}

/* ── Model tag ── */
.mtag {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 4px;
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.3px;
    color: var(--text-light);
    border: 1px solid var(--border);
    margin: 1px 2px;
}

/* ── Section label ── */
.section-label {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--accent);
    margin-bottom: 0.5rem;
}

/* ── Divider ── */
.subtle-hr {
    border: none;
    border-top: 1px solid var(--border-light);
    margin: 1.5rem 0;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    background: var(--warm-white) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    color: var(--text) !important;
}

/* ── Content area ── */
div[data-testid="stExpander"] details {
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}

/* ── Progress bar ── */
div[data-testid="stProgress"] > div > div {
    background: var(--accent) !important;
}

/* ── Selectbox ── */
div[data-baseweb="select"] {
    border-radius: 8px;
}

/* ── Hide decoration ── */
.stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────── Initialize ─────────────────────────────
provider = FreeAIProvider()


# ──────────────────────────── Helpers ────────────────────────────────

def parse_days_from_path(content: str) -> list:
    days = []
    pattern = r"##\s*Day\s*(\d+)\s*:\s*(.+?)(?=\n##\s*Day|\Z)"
    for m in re.finditer(pattern, content, re.DOTALL):
        num = int(m.group(1))
        full_block = m.group(0).strip()
        title_line = m.group(2).strip().split("\n")[0].strip()
        subtopics = []
        for line in full_block.split("\n")[1:]:
            line = line.strip()
            if line.startswith("- ") or line.startswith("* "):
                subtopics.append(line[2:])
            elif re.match(r"^\d+\.", line):
                subtopics.append(re.sub(r"^\d+\.\s*", "", line))
        days.append({
            "number": num,
            "title": title_line,
            "subtopics": ", ".join(subtopics) if subtopics else title_line,
            "raw": full_block,
        })
    return days


# ──────────────────────────── HERO ───────────────────────────────────

st.markdown(
    '<div class="hero">'
    '<div class="hero-title">DeepStudy</div>'
    '<div class="hero-accent"></div>'
    '<p class="hero-sub">'
    'Enter any topic. Get a structured study plan.<br>'
    'Generate <strong>complete, textbook-level study resources</strong> for every day — '
    'not summaries, not outlines, actual content you learn from.'
    '</p>'
    '<div class="hero-tags">'
    '<span class="tag-free">Free</span>'
    '<span class="tag-open">No sign-in</span>'
    '<span class="tag-ai">Multi-AI</span>'
    '</div>'
    '</div>',
    unsafe_allow_html=True,
)


# ── Sidebar ──
with st.sidebar:
    st.markdown("#### Settings")
    resolution = st.selectbox("Download resolution", ["4K (3840px)", "8K (7680px)"], index=0)
    res_key = resolution.split(" ")[0]
    st.divider()
    st.markdown("#### AI Engine")
    st.caption("Content is generated using free AI models. No API keys required.")
    st.markdown("**GPT-4o Mini** — primary model")


# ──────────────────────────── Topic Input ────────────────────────────

st.markdown('<div class="section-label">Topic</div>', unsafe_allow_html=True)
col_input, col_btn = st.columns([5, 1])
with col_input:
    topic = st.text_input(
        "Topic",
        placeholder="Python, Cell Biology, Machine Learning, Java, Organic Chemistry...",
        label_visibility="collapsed",
    )
with col_btn:
    generate_path = st.button("Generate", use_container_width=True)


# ──────────────────── Generate Study Path ────────────────────────────
if generate_path and topic:
    progress = st.progress(0, text="Building your study path...")
    try:
        results = provider.generate_study_path(topic)
        progress.progress(60, text="Cross-referencing AI outputs...")
        if results:
            merged = merge_contents(results)
            st.session_state["study_path"] = merged
            st.session_state["topic"] = topic
            st.session_state["days"] = parse_days_from_path(merged)
            st.session_state["path_models"] = [r[0] for r in results]
            for k in [k for k in st.session_state if k.startswith("sheet_")]:
                del st.session_state[k]
            progress.progress(100, text="Study path ready.")
        else:
            progress.empty()
            st.error("Could not generate content. Please try again.")
    except Exception as e:
        progress.empty()
        st.error(f"Something went wrong: {str(e)[:200]}")
elif generate_path and not topic:
    st.warning("Please enter a topic.")


# ──────────────────── Display Study Path ─────────────────────────────
if "study_path" in st.session_state and "days" in st.session_state:
    topic_name = st.session_state["topic"]
    days = st.session_state["days"]

    st.markdown('<hr class="subtle-hr">', unsafe_allow_html=True)

    # Path header
    col_t, col_m = st.columns([3, 2])
    with col_t:
        st.markdown(f"### {topic_name}")
        st.caption(f"{len(days)} days  ·  structured learning path")
    with col_m:
        tags = "".join(
            f'<span class="mtag">{n}</span>' for n in st.session_state.get("path_models", [])
        )
        if tags:
            st.markdown(f'<div style="text-align:right; padding-top:10px">{tags}</div>', unsafe_allow_html=True)

    with st.expander("View full study plan", expanded=False):
        st.markdown(st.session_state["study_path"])

    st.markdown('<hr class="subtle-hr">', unsafe_allow_html=True)

    # ── Day Resource Generation ──
    st.markdown('<div class="section-label">Generate Resources</div>', unsafe_allow_html=True)
    st.markdown(
        '<p style="color:var(--text-light); font-size:0.88rem; margin-top:-2px; margin-bottom:1rem">'
        'Select a day below. Multiple AI models will generate complete study material — '
        'theory, worked examples, and practice problems.</p>',
        unsafe_allow_html=True,
    )

    day_options = [f"Day {d['number']}: {d['title']}" for d in days]
    selected_option = st.selectbox("Day", day_options, label_visibility="collapsed")
    selected_idx = day_options.index(selected_option)
    selected_day = days[selected_idx]

    # Day card
    st.markdown(
        f'<div class="card">'
        f'<div class="card-label">Day {selected_day["number"]}</div>'
        f'<h4>{selected_day["title"]}</h4>'
        f'<p>{selected_day["subtopics"]}</p>'
        f'</div>',
        unsafe_allow_html=True,
    )

    col_gen, _ = st.columns([1, 3])
    with col_gen:
        gen_sheet = st.button(
            f"Generate Day {selected_day['number']}",
            use_container_width=True,
        )

    sheet_key = f"sheet_{selected_day['number']}"

    if gen_sheet:
        progress = st.progress(0, text="Generating theory and explanations...")
        try:
            results = provider.generate_day_resource(
                topic_name,
                selected_day["number"],
                selected_day["title"],
                selected_day["subtopics"],
            )
            progress.progress(75, text="Merging content from multiple models...")
            if results:
                header = (
                    f"# Day {selected_day['number']}: {selected_day['title']}\n"
                    f"### {topic_name}\n\n---\n\n"
                )
                merged = merge_contents(results)
                st.session_state[sheet_key] = header + merged
                st.session_state[f"models_{selected_day['number']}"] = [r[0] for r in results]
                progress.progress(100, text="Resources ready.")
            else:
                progress.empty()
                st.error("Generation failed. Please try again.")
        except Exception as e:
            progress.empty()
            st.error(f"Error: {str(e)[:200]}")

    # ── Display Resource ──
    if sheet_key in st.session_state:
        content = st.session_state[sheet_key]

        st.markdown('<hr class="subtle-hr">', unsafe_allow_html=True)

        col_h, col_m = st.columns([3, 2])
        with col_h:
            st.markdown(f"### Day {selected_day['number']} — {selected_day['title']}")
            st.caption("Complete study material — read and learn directly from this.")
        with col_m:
            models_used = st.session_state.get(f"models_{selected_day['number']}", [])
            tags = "".join(f'<span class="mtag">{n}</span>' for n in models_used)
            if tags:
                st.markdown(f'<div style="text-align:right; padding-top:10px">{tags}</div>', unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown(content)

        st.markdown('<hr class="subtle-hr">', unsafe_allow_html=True)

        # Downloads
        st.markdown('<div class="section-label">Download</div>', unsafe_allow_html=True)
        col_img, col_md = st.columns(2)

        with col_img:
            with st.spinner("Rendering image..."):
                img_title = f"{topic_name} — Day {selected_day['number']}: {selected_day['title']}"
                img_bytes = render_sheet_to_image(title=img_title, content=content, resolution=res_key)
            size_mb = len(img_bytes) / (1024 * 1024)
            st.download_button(
                label=f"Download {res_key} Image  ({size_mb:.1f} MB)",
                data=img_bytes,
                file_name=f"{topic_name.replace(' ', '_')}_Day_{selected_day['number']}.png",
                mime="image/png",
                use_container_width=True,
            )

        with col_md:
            st.download_button(
                label="Download Markdown",
                data=content,
                file_name=f"{topic_name.replace(' ', '_')}_Day_{selected_day['number']}.md",
                mime="text/markdown",
                use_container_width=True,
            )

    # ── Progress tracker ──
    generated = sorted([k for k in st.session_state if k.startswith("sheet_")])
    if generated:
        st.markdown('<hr class="subtle-hr">', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Progress</div>', unsafe_allow_html=True)
        pills = ""
        for key in generated:
            day_num = int(key.replace("sheet_", ""))
            d = next((d for d in days if d["number"] == day_num), None)
            title = d["title"][:25] if d else ""
            pills += f'<span class="pill pill-done">Day {day_num}: {title}</span> '
        remaining = [d for d in days if f"sheet_{d['number']}" not in st.session_state]
        for d in remaining[:5]:
            pills += f'<span class="pill">Day {d["number"]}: {d["title"][:25]}</span> '
        if len(remaining) > 5:
            pills += f'<span class="pill">+{len(remaining) - 5} more</span>'
        st.markdown(pills, unsafe_allow_html=True)

# ──────────────────── Landing Features ───────────────────────────────
else:
    st.markdown('<hr class="subtle-hr">', unsafe_allow_html=True)
    cols = st.columns(3)
    features = [
        ("A", "Deep Resources",
         "Full textbook-level content with thorough explanations, worked examples, and practice — not summaries."),
        ("B", "Multi-AI",
         "Multiple AI models each contribute theory, examples, and exercises. Cross-referenced for depth."),
        ("C", "Offline Sheets",
         "Download each day's material as a high-resolution 4K or 8K image to study anywhere, anytime."),
    ]
    for col, (icon, title, desc) in zip(cols, features):
        with col:
            st.markdown(
                f'<div class="feature-card">'
                f'<div class="feature-icon">{icon}</div>'
                f'<h4>{title}</h4>'
                f'<p>{desc}</p>'
                f'</div>',
                unsafe_allow_html=True,
            )
    st.markdown(
        '<p style="text-align:center; color:var(--text-light); margin-top:1.5rem; font-size:0.9rem">'
        'Enter a topic above and click Generate to begin.</p>',
        unsafe_allow_html=True,
    )
