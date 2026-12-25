import csv
import io
import re
import sqlite3
from datetime import datetime

import fitz  # PyMuPDF
import streamlit as st

st.set_page_config(
    page_title="Smart Resume & Job Matcher",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

      html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      }

      #MainMenu, footer, header[data-testid="stHeader"] {
        visibility: hidden;
        height: 0px;
      }

      .stApp {
        background:
          radial-gradient(circle at 10% 6%, rgba(14, 165, 233, 0.16), transparent 34%),
          radial-gradient(circle at 90% 10%, rgba(139, 92, 246, 0.15), transparent 36%),
          radial-gradient(circle at 50% 100%, rgba(16, 185, 129, 0.08), transparent 42%),
          #060a13;
        color: #f1f5f9;
      }

      .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.8rem;
        max-width: 1240px;
      }

      /* Sidebar polish */
      [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0b1220 0%, #090e19 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.15);
      }

      /* Hero Banner */
      .hero {
        position: relative;
        background: linear-gradient(135deg, rgba(15, 23, 42, 0.95) 0%, rgba(30, 41, 59, 0.86) 60%, rgba(49, 46, 129, 0.35) 100%);
        border: 1px solid rgba(125, 211, 252, 0.22);
        border-radius: 22px;
        padding: 28px 32px;
        margin-bottom: 22px;
        box-shadow: 0 24px 60px rgba(0, 0, 0, 0.5);
        overflow: hidden;
      }
      .hero::after {
        content: "";
        position: absolute;
        right: -60px;
        top: -60px;
        width: 220px;
        height: 220px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(56, 189, 248, 0.22), transparent 70%);
        pointer-events: none;
      }
      .hero-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
      }
      .hero-tag {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #7dd3fc;
        background: rgba(14, 165, 233, 0.14);
        border: 1px solid rgba(125, 211, 252, 0.32);
        padding: 5px 12px;
        border-radius: 999px;
        margin-bottom: 12px;
      }
      .hero h1 {
        font-size: clamp(1.9rem, 3.2vw, 2.65rem);
        font-weight: 800;
        letter-spacing: -0.03em;
        line-height: 1.12;
        margin: 0 0 8px 0;
        background: linear-gradient(90deg, #ffffff 0%, #bae6fd 52%, #e9d5ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
      }
      .hero p {
        font-size: 1rem;
        color: #94a3b8;
        margin: 0;
        max-width: 760px;
        line-height: 1.55;
      }
      .hero-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
      }
      .chip {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.75rem;
        color: #cbd5e1;
        background: rgba(15, 23, 42, 0.75);
        border: 1px solid rgba(148, 163, 184, 0.24);
        padding: 6px 12px;
        border-radius: 10px;
      }

      /* Surface Cards */
      .glass-card {
        background: rgba(15, 23, 42, 0.84);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 18px;
        padding: 22px 24px;
        box-shadow: 0 14px 36px rgba(0, 0, 0, 0.32);
      }
      .step-pill {
        display: inline-block;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #38bdf8;
        margin-bottom: 6px;
      }
      .card-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: #f8fafc;
        margin-bottom: 12px;
      }

      /* Circular Progress Ring */
      .ring-wrap {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 10px 0 4px 0;
      }
      .ring {
        width: 204px;
        height: 204px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        padding: 15px;
      }
      .ring-inner {
        width: 100%;
        height: 100%;
        border-radius: 50%;
        background: #070c16;
        border: 1px solid rgba(148, 163, 184, 0.16);
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
      }
      .ring-score {
        font-family: 'JetBrains Mono', monospace;
        font-size: 2.45rem;
        font-weight: 700;
        color: #ffffff;
        line-height: 1;
      }
      .ring-sub {
        font-size: 0.72rem;
        color: #94a3b8;
        margin-top: 6px;
        text-transform: uppercase;
        letter-spacing: 0.09em;
      }
      .verdict-pill {
        margin-top: 16px;
        padding: 6px 16px;
        border-radius: 999px;
        font-size: 0.85rem;
        font-weight: 700;
      }

      /* KPI Tiles */
      .kpi-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 14px;
        margin-bottom: 14px;
      }
      .kpi {
        background: linear-gradient(180deg, rgba(30, 41, 59, 0.78) 0%, rgba(15, 23, 42, 0.88) 100%);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 16px;
        padding: 16px 18px;
      }
      .kpi-val {
        font-family: 'JetBrains Mono', monospace;
        font-size: 1.9rem;
        font-weight: 700;
        line-height: 1.1;
      }
      .kpi-lbl {
        font-size: 0.82rem;
        color: #94a3b8;
        margin-top: 5px;
      }

      /* Coverage Bar */
      .cov-track {
        width: 100%;
        height: 10px;
        background: rgba(30, 41, 59, 0.9);
        border-radius: 999px;
        overflow: hidden;
        margin-top: 8px;
      }
      .cov-fill {
        height: 100%;
        border-radius: 999px;
        background: linear-gradient(90deg, #0ea5e9, #10b981);
      }

      /* Badges */
      .badge-wrap { display: flex; flex-wrap: wrap; gap: 8px; }
      .pill {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.79rem;
        font-weight: 600;
        padding: 6px 13px;
        border-radius: 999px;
      }
      .pill-match {
        color: #6ee7b7;
        background: rgba(16, 185, 129, 0.14);
        border: 1px solid rgba(16, 185, 129, 0.45);
      }
      .pill-miss {
        color: #fda4af;
        background: rgba(244, 63, 94, 0.14);
        border: 1px solid rgba(244, 63, 94, 0.45);
      }
      .empty-txt { color: #64748b; font-size: 0.92rem; }

      /* Primary CTA */
      .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #0284c7 0%, #4f46e5 55%, #7c3aed 100%);
        color: #ffffff;
        font-weight: 700;
        font-size: 1.02rem;
        border: none;
        border-radius: 14px;
        padding: 0.78rem 1.4rem;
        box-shadow: 0 12px 28px rgba(79, 70, 229, 0.35);
      }
      .stButton > button[kind="primary"]:hover {
        filter: brightness(1.08);
      }

      mark {
        background: rgba(251, 191, 36, 0.92);
        color: #090e1a;
        padding: 1px 5px;
        border-radius: 4px;
        font-weight: 700;
      }
    </style>
    """,
    unsafe_allow_html=True,
)

SKILL_BANK = [
    "python", "c++", "java", "kotlin", "javascript", "sql", "mysql", "sqlite",
    "html", "css", "git", "github", "dsa", "data structures", "algorithms",
    "dbms", "oops", "rest api", "flask", "django", "fastapi", "streamlit",
    "excel", "qgis", "problem solving", "communication", "debugging", "testing", "linux"
]

DB_PATH = "matcher_app.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS match_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_name TEXT,
            role_title TEXT,
            score REAL,
            matched_skills TEXT,
            missing_skills TEXT,
            created_at TEXT
        )
    """)
    conn.commit()
    conn.close()


def extract_pdf_text(uploaded_file) -> str:
    pdf_bytes = uploaded_file.read()
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    pages = [page.get_text("text") for page in doc]
    doc.close()
    return "\n".join(pages).strip()


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9+#\s]", " ", text.lower())).strip()


def extract_skills(text: str) -> list[str]:
    clean = " " + normalize_text(text) + " "
    found = []
    for skill in SKILL_BANK:
        pattern = r"(?:^|\s)" + re.escape(skill) + r"(?:\s|$)"
        if re.search(pattern, clean):
            found.append(skill)
    return found


def find_highlighted_snippets(text: str, query: str, window: int = 85) -> list[str]:
    query = query.strip()
    if not query:
        return []
    pattern = re.compile(re.escape(query), re.IGNORECASE)
    snippets = []
    for match in pattern.finditer(text):
        start = max(0, match.start() - window)
        end = min(len(text), match.end() + window)
        chunk = re.sub(r"\s+", " ", text[start:end]).strip()
        highlighted = pattern.sub(lambda m: f"<mark>{m.group(0)}</mark>", chunk)
        snippets.append(f"...{highlighted}...")
        if len(snippets) >= 5:
            break
    return snippets


def build_ring_html(score: float) -> str:
    if score >= 75:
        color, glow, verdict, bg, fg = "#10b981", "rgba(16,185,129,0.38)", "Strong Fit", "rgba(16,185,129,0.16)", "#6ee7b7"
    elif score >= 45:
        color, glow, verdict, bg, fg = "#f59e0b", "rgba(245,158,11,0.38)", "Moderate Fit", "rgba(245,158,11,0.16)", "#fcd34d"
    else:
        color, glow, verdict, bg, fg = "#f43f5e", "rgba(244,63,94,0.38)", "Needs Work", "rgba(244,63,94,0.16)", "#fda4af"

    deg = round((score / 100.0) * 360, 1)
    return f"""
    <div class="ring-wrap">
      <div class="ring" style="background: conic-gradient({color} {deg}deg, rgba(51,65,85,0.5) {deg}deg); box-shadow: 0 0 42px {glow};">
        <div class="ring-inner">
          <div class="ring-score">{score}%</div>
          <div class="ring-sub">Match Score</div>
        </div>
      </div>
      <div class="verdict-pill" style="background:{bg}; color:{fg}; border:1px solid {color};">{verdict}</div>
    </div>
    """


def build_badges_html(skills: list[str], kind: str) -> str:
    if not skills:
        msg = "No matching skills detected yet." if kind == "match" else "Zero gaps — all tracked skills covered!"
        return f'<span class="empty-txt">{msg}</span>'
    cls = "pill-match" if kind == "match" else "pill-miss"
    pills = "".join(f'<span class="pill {cls}">{s.upper()}</span>' for s in skills)
    return f'<div class="badge-wrap">{pills}</div>'


def save_log(name: str, role: str, score: float, matched: list[str], missing: list[str]):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO match_logs
           (candidate_name, role_title, score, matched_skills, missing_skills, created_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (
            name or "Candidate",
            role or "Target Role",
            score,
            ", ".join(s.upper() for s in matched),
            ", ".join(s.upper() for s in missing),
            datetime.now().strftime("%Y-%m-%d %H:%M"),
        ),
    )
    conn.commit()
    conn.close()


def load_logs():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        SELECT created_at, candidate_name, role_title, score, matched_skills, missing_skills
        FROM match_logs
        ORDER BY id DESC
        LIMIT 12
    """)
    rows = cur.fetchall()
    conn.close()
    return rows


def generate_csv(name: str, role: str, score: float, matched: list[str], missing: list[str]) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Candidate", "Role", "Match Score (%)", "Matched Skills", "Missing Skills"])
    writer.writerow([
        name or "Candidate",
        role or "Target Role",
        score,
        ", ".join(s.upper() for s in matched),
        ", ".join(s.upper() for s in missing),
    ])
    return buf.getvalue()


init_db()

# Hero Banner
st.markdown(
    """
    <div class="hero">
      <div class="hero-row">
        <div>
          <div class="hero-tag">✨ Talent Intelligence Studio</div>
          <h1>Smart Resume &amp; Job Matcher</h1>
          <p>Instant PDF parsing, circular compatibility scoring, skill-gap pills, highlighted keyword search, and SQLite audit history.</p>
        </div>
        <div class="hero-badges">
          <span class="chip">Python</span>
          <span class="chip">Streamlit</span>
          <span class="chip">PyMuPDF</span>
          <span class="chip">SQLite</span>
        </div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Clean Sidebar (no demo button)
with st.sidebar:
    st.markdown("### Profile Settings")
    candidate_name = st.text_input("Candidate Name", value="Sneha")
    role_title = st.text_input("Target Role", value="Software / Data Intern")
    st.divider()
    st.markdown("### Architecture")
    st.caption("1. PDF text extraction via PyMuPDF")
    st.caption("2. Regex skill normalization & gap scoring")
    st.caption("3. Persistent logging in SQLite")

# Inputs
left, right = st.columns(2, gap="large")

with left:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="step-pill">Step 01</div><div class="card-title">Resume Source</div>', unsafe_allow_html=True)
    uploaded_pdf = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    fallback_resume = st.text_area(
        "Or paste resume text",
        height=165,
        placeholder="Paste your education, projects, and technical skills...",
    )
    st.caption(f"{len(fallback_resume.split())} words pasted")
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="step-pill">Step 02</div><div class="card-title">Job Description</div>', unsafe_allow_html=True)
    jd_text = st.text_area(
        "Paste role requirements",
        height=242,
        placeholder="Paste required skills, responsibilities, and qualifications...",
    )
    st.caption(f"{len(jd_text.split())} words in JD")
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
run_btn = st.button("Run Smart Match Analysis", type="primary", use_container_width=True)

if run_btn:
    resume_text = extract_pdf_text(uploaded_pdf) if uploaded_pdf else fallback_resume.strip()
    if not resume_text or not jd_text.strip():
        st.error("Please upload a PDF (or paste resume text) and enter a job description.")
    else:
        jd_skills = extract_skills(jd_text)
        res_skills = extract_skills(resume_text)
        res_set = set(res_skills)

        matched = [s for s in jd_skills if s in res_set]
        missing = [s for s in jd_skills if s not in res_set]
        score = round((len(matched) / len(jd_skills)) * 100, 1) if jd_skills else 0.0

        st.session_state["last_result"] = {
            "name": candidate_name,
            "role": role_title,
            "score": score,
            "matched": matched,
            "missing": missing,
            "resume_text": resume_text,
            "jd_count": len(jd_skills),
        }
        save_log(candidate_name, role_title, score, matched, missing)

# Results Dashboard
if "last_result" in st.session_state:
    res = st.session_state["last_result"]
    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)

    ring_col, details_col = st.columns([1.05, 1.95], gap="large")

    with ring_col:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="step-pill">Compatibility</div><div class="card-title">Match Score Ring</div>', unsafe_allow_html=True)
        st.markdown(build_ring_html(res["score"]), unsafe_allow_html=True)
        st.markdown(
            f"""
            <div style="margin-top:16px;">
              <div style="display:flex;justify-content:space-between;font-size:0.8rem;color:#94a3b8;">
                <span>Skill Coverage</span>
                <span style="font-family:'JetBrains Mono',monospace;color:#e2e8f0;">{len(res["matched"])}/{res["jd_count"]}</span>
              </div>
              <div class="cov-track"><div class="cov-fill" style="width:{min(max(res["score"], 0), 100)}%;"></div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown("<div style='height:16px;'></div>", unsafe_allow_html=True)
        csv_bytes = generate_csv(res["name"], res["role"], res["score"], res["matched"], res["missing"])
        st.download_button(
            "Export Report (CSV)",
            data=csv_bytes,
            file_name="resume_match_report.csv",
            mime="text/csv",
            use_container_width=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)

    with details_col:
        st.markdown(
            f"""
            <div class="kpi-grid">
              <div class="kpi"><div class="kpi-val" style="color:#7dd3fc;">{res["jd_count"]}</div><div class="kpi-lbl">JD Skills Tracked</div></div>
              <div class="kpi"><div class="kpi-val" style="color:#34d399;">{len(res["matched"])}</div><div class="kpi-lbl">Matched Skills</div></div>
              <div class="kpi"><div class="kpi-val" style="color:#fb7185;">{len(res["missing"])}</div><div class="kpi-lbl">Missing Gaps</div></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<div class="glass-card" style="margin-bottom:14px;">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Matched Skills</div>', unsafe_allow_html=True)
        st.markdown(build_badges_html(res["matched"], "match"), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Missing Skills (Skill Gap)</div>', unsafe_allow_html=True)
        st.markdown(build_badges_html(res["missing"], "miss"), unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
    t1, t2, t3, t4 = st.tabs(["Resume Tips", "Keyword Search", "Extracted Text", "Match History"])

    with t1:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        if res["missing"]:
            for skill in res["missing"]:
                st.markdown(f"- **{skill.upper()}**: Add only if genuine — back it with a concrete project or measurable outcome.")
        else:
            st.success("Strong alignment across all tracked keywords in this job description.")
        st.markdown("</div>", unsafe_allow_html=True)

    with t2:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        q = st.text_input("Search inside extracted resume", placeholder="e.g., python, sql, project")
        if q:
            hits = find_highlighted_snippets(res["resume_text"], q)
            if hits:
                for h in hits:
                    st.markdown(f'<div class="kpi" style="margin-bottom:10px;font-size:0.92rem;">{h}</div>', unsafe_allow_html=True)
            else:
                st.info("No matching snippets found.")
        st.markdown("</div>", unsafe_allow_html=True)

    with t3:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        st.text_area("Extracted Resume Text", value=res["resume_text"][:5000], height=240, disabled=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with t4:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        logs = load_logs()
        if logs:
            st.dataframe(
                [
                    {
                        "Time": r[0],
                        "Candidate": r[1],
                        "Role": r[2],
                        "Score (%)": r[3],
                        "Matched": r[4],
                        "Missing": r[5],
                    }
                    for r in logs
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.caption("No match history saved yet.")
        st.markdown("</div>", unsafe_allow_html=True)
