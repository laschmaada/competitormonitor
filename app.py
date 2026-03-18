import streamlit as st
import os
import json
import glob
from datetime import datetime
from pipeline import run_monitor

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Competitor Intelligence Monitor",
    layout="wide",
    page_icon="🔍"
)

# --- CUSTOM CSS (Premium Dark Theme) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Roboto+Mono:wght@400;700&display=swap');

    :root {
        --bg-color: #0f0f0f;
        --accent-color: #00f5c4;
        --text-color: #e0e0e0;
        --card-bg: #1a1a1a;
    }

    .main, .stApp {
        background-color: var(--bg-color);
        color: var(--text-color);
        font-family: 'Roboto Mono', monospace;
    }

    h1, h2, h3 {
        color: var(--accent-color) !important;
    }

    .stButton>button {
        background-color: var(--accent-color);
        color: #0f0f0f;
        border-radius: 5px;
        border: none;
        font-weight: bold;
        transition: 0.3s;
        width: 100%;
    }

    .stButton>button:hover {
        background-color: #00d1a7;
        box-shadow: 0px 0px 15px var(--accent-color);
    }

    .comp-card {
        background-color: var(--card-bg);
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid var(--accent-color);
        margin-bottom: 10px;
    }

    .urgency-high { color: #ff4b4b; font-weight: bold; }
    .urgency-medium { color: #ffa500; font-weight: bold; }
    .urgency-low { color: #00f5c4; font-weight: bold; }

    .report-item {
        background: #262626;
        padding: 10px;
        border-radius: 5px;
        margin-bottom: 5px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
</style>
""", unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
if "competitors" not in st.session_state:
    st.session_state.competitors = []
if "last_results" not in st.session_state:
    st.session_state.last_results = None

# --- HEADER ---
st.title("🔍 Competitor Intelligence Monitor")
st.markdown("---")

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["🎯 Competitors", "📊 Monitor", "📋 Reports"])

# --- TAB 1: COMPETITORS ---
with tab1:
    st.subheader("Manage Competitors")
    
    with st.form("add_competitor_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Competitor Name")
            website = st.text_input("Website URL")
        with col2:
            blog = st.text_input("Blog URL")
            landing = st.text_input("Landing Page URL")
        
        submitted = st.form_submit_button("Add Competitor")
        if submitted:
            if name and website:
                st.session_state.competitors.append({
                    "name": name,
                    "website": website,
                    "blog": blog,
                    "landing_page": landing
                })
                st.success(f"Added {name}")
            else:
                st.error("Name and Website are required.")

    st.markdown("### Tracked Competitors")
    if not st.session_state.competitors:
        st.info("No competitors added yet.")
    else:
        for idx, comp in enumerate(st.session_state.competitors):
            with st.container():
                st.markdown(f"""
                <div class="comp-card">
                    <h4>{comp['name']}</h4>
                    <p>🌐 {comp['website']}<br>📝 {comp['blog']}<br>🏠 {comp['landing_page']}</p>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"🗑️ Remove {comp['name']}", key=f"del_{idx}"):
                    st.session_state.competitors.pop(idx)
                    st.rerun()

# --- TAB 2: MONITOR ---
with tab2:
    st.subheader("Live Monitoring")
    st.write(f"Tracking **{len(st.session_state.competitors)}** competitors.")
    
    if st.button("▶ Run Monitor", type="primary"):
        if not st.session_state.competitors:
            st.warning("Please add competitors first.")
        else:
            with st.spinner("Analyzing competitors in parallel..."):
                results = run_monitor(st.session_state.competitors)
                st.session_state.last_results = results
                st.success("Monitoring complete!")

    if st.session_state.last_results:
        for res in st.session_state.last_results:
            # Urgency Badge
            urgency = res.get("urgency", "low").lower()
            badge = "🔴 High" if urgency == "high" else "🟡 Medium" if urgency == "medium" else "🟢 Low"
            
            with st.container():
                st.markdown(f"### {res['competitor_name']} - {badge}")
                st.markdown(f"**{res.get('headline_change', 'Snapshot Update')}**")
                
                with st.expander("📺 Ads Analysis"):
                    st.json(res.get("ads_analysis", {}))
                with st.expander("✍️ Blog Analysis"):
                    st.json(res.get("blog_analysis", {}))
                with st.expander("📄 Landing Page Analysis"):
                    st.json(res.get("landing_page_analysis", {}))
                
                st.info(f"**Recommended Action:** {res.get('recommended_action', 'Continue monitoring.')}")
                st.write(res.get("diff_summary", "Detailed comparison complete."))
                st.markdown("---")

# --- TAB 3: REPORTS ---
with tab3:
    st.subheader("Historical Reports")
    
    if not os.path.exists("output"):
        os.makedirs("output")
        
    reports = sorted(glob.glob("output/*.json"), reverse=True)
    
    if not reports:
        st.info("No reports generated yet.")
    else:
        # Show specific report viewer
        selected_report = st.selectbox("Select a report to view", reports)
        
        if selected_report:
            with open(selected_report, "r") as f:
                data = json.load(f)
            
            col1, col2 = st.columns([3, 1])
            with col1:
                st.caption(f"File: {selected_report}")
            with col2:
                with open(selected_report, "rb") as f:
                    st.download_button("📥 Download JSON", f, file_name=os.path.basename(selected_report))
            
            st.json(data)

        st.markdown("### All Files")
        for r in reports:
             st.markdown(f"""
             <div class="report-item">
                <span>📄 {os.path.basename(r)}</span>
             </div>
             """, unsafe_allow_html=True)
