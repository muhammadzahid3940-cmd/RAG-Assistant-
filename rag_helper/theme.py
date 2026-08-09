import streamlit as st

FONTS = """
@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900&family=IBM+Plex+Mono:ital,wght@0,300..700;1,300..700&display=swap');
"""

CSS = FONTS + """
:root {
  --ink: #12100C;
  --ink-2: #17140F;
  --ink-3: #1D1912;
  --hairline: #2B2418;
  --cream: #EAE0C8;
  --cream-dim: #A89B7F;
  --cream-faint: #6F654F;
  --amber: #E8A33D;
  --amber-soft: rgba(232, 163, 61, 0.14);
  --vermilion: #E4572E;
  --sage: #8FAE7B;
}

/* ---------- canvas ---------- */
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(1100px 620px at 82% -8%, rgba(228, 87, 46, 0.10), transparent 60%),
    radial-gradient(900px 560px at -10% 108%, rgba(232, 163, 61, 0.08), transparent 60%),
    var(--ink);
  color: var(--cream);
}
[data-testid="stHeader"] { background: transparent; }

/* film grain overlay */
[data-testid="stAppViewContainer"]::after {
  content: "";
  position: fixed;
  inset: 0;
  z-index: 999;
  pointer-events: none;
  opacity: 0.05;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)' opacity='0.6'/%3E%3C/svg%3E");
}

/* ---------- typography ---------- */
html, body, [class*="css"], [data-testid="stAppViewContainer"] {
  font-family: "IBM Plex Mono", monospace;
}
[data-testid="stMarkdownContainer"] p {
  font-family: "IBM Plex Mono", monospace;
  line-height: 1.65;
}
h1, h2, h3, h4 {
  font-family: "Fraunces", serif !important;
  color: var(--cream) !important;
  letter-spacing: 0.01em;
}
[data-testid="stHeading"] h1 {
  font-weight: 620;
  font-size: 2.35rem !important;
  position: relative;
}
[data-testid="stHeading"] h1::after {
  content: "";
  display: block;
  width: 72px;
  height: 3px;
  margin-top: 10px;
  background: linear-gradient(90deg, var(--amber), var(--vermilion));
  animation: sweep 0.9s cubic-bezier(0.22, 1, 0.36, 1) both;
  transform-origin: left;
}
@keyframes sweep {
  from { transform: scaleX(0); opacity: 0; }
  to   { transform: scaleX(1); opacity: 1; }
}
[data-testid="stHeading"] h2 { font-weight: 580; font-size: 1.5rem !important; }
[data-testid="stHeading"] h3 { font-weight: 560; font-size: 1.15rem !important; }

/* ---------- brand masthead ---------- */
.brand {
  padding: 2.2rem 0 0.4rem 0;
  animation: rise 0.7s cubic-bezier(0.22, 1, 0.36, 1) both;
}
.brand .kicker {
  font-family: "IBM Plex Mono", monospace;
  font-size: 0.72rem;
  letter-spacing: 0.32em;
  text-transform: uppercase;
  color: var(--amber);
  margin-bottom: 0.9rem;
  display: flex;
  align-items: center;
  gap: 0.6rem;
}
.brand .kicker::before {
  content: "";
  width: 26px; height: 1px;
  background: var(--amber);
}
.brand h1 {
  font-family: "Fraunces", serif;
  font-weight: 700;
  font-style: italic;
  font-size: 3.4rem;
  line-height: 1.02;
  margin: 0;
  color: var(--cream);
  animation: rise 0.7s 0.12s cubic-bezier(0.22, 1, 0.36, 1) both;
}
@keyframes rise {
  from { opacity: 0; transform: translateY(14px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
  background: var(--ink-2);
  border-right: 1px solid var(--hairline);
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
  font-family: "IBM Plex Mono", monospace;
}
[data-testid="stSidebar"] [data-testid="stHeading"] h1 { font-size: 1.05rem !important; }
[data-testid="stSidebar"] [data-testid="stHeading"] h1::after { display: none; }
[data-testid="stSidebar"] [data-testid="stHeading"] h2,
[data-testid="stSidebar"] [data-testid="stHeading"] h3 {
  font-size: 0.82rem !important;
  font-family: "IBM Plex Mono", monospace !important;
  text-transform: uppercase;
  letter-spacing: 0.28em;
  color: var(--cream-dim) !important;
  border-top: 1px solid var(--hairline);
  padding-top: 1.1rem;
}

/* radio nav */
[data-testid="stSidebar"] [role="radiogroup"] label {
  font-family: "IBM Plex Mono", monospace;
  font-size: 0.85rem;
  letter-spacing: 0.06em;
  border: 1px solid transparent;
  border-radius: 0;
  transition: all 0.18s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  color: var(--amber);
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"] {
  background: var(--amber-soft);
  border-color: var(--hairline);
  border-left: 3px solid var(--amber);
}

/* ---------- inputs ---------- */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stTextArea"] textarea {
  background: var(--ink-3) !important;
  border: 1px solid var(--hairline) !important;
  border-radius: 2px !important;
  color: var(--cream) !important;
  font-family: "IBM Plex Mono", monospace !important;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
  border-color: var(--amber) !important;
  box-shadow: 0 0 0 1px var(--amber) !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within {
  border-color: var(--amber) !important;
  box-shadow: 0 0 0 1px var(--amber) !important;
}
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label p {
  font-family: "IBM Plex Mono", monospace !important;
  font-size: 0.78rem !important;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--cream-dim) !important;
}

/* slider */
[data-testid="stSlider"] [role="slider"] {
  background: var(--amber);
  border: 2px solid var(--ink);
}
[data-testid="stSlider"] [data-baseweb="slider"] > div > div {
  background: var(--hairline);
}
[data-testid="stSlider"] [data-baseweb="slider"] > div > div > div {
  background: linear-gradient(90deg, var(--amber), var(--vermilion));
}

/* buttons */
[data-testid="stBaseButton-primary"] button,
[data-testid="stBaseButton-secondary"] button,
[data-testid="stBaseButton-tertiary"] button,
[data-testid="stBaseButton-minimal"] button {
  font-family: "IBM Plex Mono", monospace;
  font-size: 0.78rem;
  letter-spacing: 0.16em;
  text-transform: uppercase;
  border-radius: 2px;
  border: 1px solid var(--hairline);
  transition: all 0.18s ease;
}
[data-testid="stBaseButton-primary"] button {
  background: var(--amber) !important;
  color: var(--ink) !important;
  border-color: var(--amber);
  font-weight: 600;
}
[data-testid="stBaseButton-primary"] button:hover {
  background: var(--vermilion) !important;
  border-color: var(--vermilion);
  transform: translateY(-1px);
  box-shadow: 0 6px 22px rgba(228, 87, 46, 0.35);
}
[data-testid="stBaseButton-secondary"] button {
  background: var(--ink-3) !important;
  color: var(--cream) !important;
}
[data-testid="stBaseButton-secondary"] button:hover {
  border-color: var(--amber);
  color: var(--amber);
}

/* ---------- chat ---------- */
[data-testid="stChatMessage"] {
  background: var(--ink-2);
  border: 1px solid var(--hairline);
  border-radius: 3px;
  padding: 1rem 1.1rem;
  animation: msg-in 0.45s cubic-bezier(0.22, 1, 0.36, 1) both;
}
[data-testid="stChatMessage"][data-testid="stChatMessage-assistant"] {
  border-left: 3px solid var(--amber);
}
[data-testid="stChatMessage"][data-testid="stChatMessage-user"] {
  background: var(--ink-3);
  border-left: 3px solid var(--vermilion);
}
@keyframes msg-in {
  from { opacity: 0; transform: translateY(10px); }
  to   { opacity: 1; transform: translateY(0); }
}
[data-testid="stChatMessageAvatarUser"],
[data-testid="stChatMessageAvatarAssistant"] {
  background: var(--amber-soft);
  border: 1px solid var(--hairline);
  border-radius: 2px;
}
[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p {
  font-family: "Fraunces", serif;
  font-size: 1.06rem;
  line-height: 1.62;
  color: var(--cream);
}

/* chat input */
[data-testid="stChatInput"] {
  border: 1px solid var(--hairline);
  border-radius: 3px;
  background: var(--ink-2);
  box-shadow: 0 -12px 34px rgba(0, 0, 0, 0.35);
}
[data-testid="stChatInput"]:focus-within {
  border-color: var(--amber);
  box-shadow: 0 0 0 1px var(--amber), 0 -12px 34px rgba(0, 0, 0, 0.35);
}
[data-testid="stChatInput"] textarea {
  font-family: "IBM Plex Mono", monospace !important;
  color: var(--cream) !important;
}

/* ---------- info / warning / error ---------- */
[data-testid="stAlert"] {
  border-radius: 2px;
  border: 1px solid var(--hairline);
  font-family: "IBM Plex Mono", monospace;
  font-size: 0.85rem;
}
[data-testid="stAlert"][data-baseweb="notification"] { background: var(--ink-2); }

/* ---------- metrics / expanders / frames ---------- */
[data-testid="stMetric"] {
  background: var(--ink-2);
  border: 1px solid var(--hairline);
  border-radius: 3px;
  padding: 0.8rem 1rem;
}
[data-testid="stMetricValue"] {
  font-family: "Fraunces", serif !important;
  font-weight: 600;
  color: var(--cream) !important;
}
[data-testid="stMetricLabel"] {
  font-family: "IBM Plex Mono", monospace !important;
  font-size: 0.7rem !important;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--cream-dim) !important;
}
[data-testid="stExpander"] {
  background: var(--ink-2);
  border: 1px solid var(--hairline);
  border-radius: 3px;
}
[data-testid="stExpander"] summary p {
  font-family: "IBM Plex Mono", monospace !important;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  font-size: 0.8rem !important;
}
[data-testid="stDataFrame"],
[data-testid="stTable"] {
  border: 1px solid var(--hairline);
  border-radius: 3px;
}
[data-testid="stCaptionContainer"] p {
  color: var(--cream-faint) !important;
  font-family: "IBM Plex Mono", monospace !important;
  font-size: 0.75rem !important;
}

/* ---------- dividers / toasts ---------- */
[data-testid="stDivider"] {
  border-color: var(--hairline) !important;
}
[data-testid="stToast"] {
  background: var(--ink-3);
  border: 1px solid var(--amber);
  border-radius: 3px;
  font-family: "IBM Plex Mono", monospace;
}
[data-testid="stToast"] p { color: var(--cream) !important; }

/* ---------- scrollbar ---------- */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: var(--ink); }
::-webkit-scrollbar-thumb { background: var(--hairline); border-radius: 0; }
::-webkit-scrollbar-thumb:hover { background: var(--cream-faint); }
"""


def inject_theme():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def brand():
    st.markdown(
        """
        <div class="brand">
          <div class="kicker">Knowledge Desk &mdash; Local RAG Archive</div>
          <h1>RAG AI&nbsp;Helper</h1>
        </div>
        """,
        unsafe_allow_html=True,
    )
