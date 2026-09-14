# app.py — Subtask 6 Streamlit UI for ClauseWise
import os
import tempfile
import pandas as pd
import streamlit as st
from pipeline import process_document
from pdf_generator import generate_contract_pdf_report

# Page Configuration
st.set_page_config(
    page_title="ClauseWise — Legal Contract Summarizer",
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom High-Contrast Styling (Compatible with Light and Dark Themes)
st.markdown("""
<style>
    /* High-contrast Header Styling */
    .title-banner {
        background: linear-gradient(135deg, #1E293B 0%, #0F172A 100%);
        padding: 1.8rem 2rem;
        border-radius: 12px;
        color: #FFFFFF !important;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .title-banner h1 {
        color: #FFFFFF !important;
        font-size: 2.2rem !important;
        font-weight: 800 !important;
        margin: 0 0 0.4rem 0 !important;
        padding: 0 !important;
    }
    .title-banner p {
        color: #94A3B8 !important;
        font-size: 1.05rem !important;
        margin: 0 !important;
    }

    /* High-Contrast Badges */
    .badge-high {
        background-color: #EF4444;
        color: #FFFFFF !important;
        padding: 5px 12px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
    }
    .badge-med {
        background-color: #F59E0B;
        color: #FFFFFF !important;
        padding: 5px 12px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
    }
    .badge-low {
        background-color: #10B981;
        color: #FFFFFF !important;
        padding: 5px 12px;
        border-radius: 6px;
        font-weight: 700;
        font-size: 0.85rem;
        display: inline-block;
    }

    /* High Contrast Light Section Subheaders */
    .section-label {
        font-size: 1.02rem;
        font-weight: 800;
        color: #FFFFFF;
        margin-top: 0.8rem;
        margin-bottom: 0.4rem;
        letter-spacing: 0.02em;
    }
</style>
""", unsafe_allow_html=True)

# Main Title Header Banner
st.markdown("""
<div class='title-banner'>
    <h1>📜 ClauseWise — Legal Contract Summarizer</h1>
    <p>AI-Powered Clause Classification, Plain-English Summarization & Risk-Effect Analysis</p>
</div>
""", unsafe_allow_html=True)

# State Management
if "clauses" not in st.session_state:
    st.session_state["clauses"] = None

def reset_analysis():
    st.session_state["clauses"] = None

# Sidebar Controls
st.sidebar.header("⚙️ Document Controls")

# INITIAL PAGE: Clean Upload View (No White Box)
if st.session_state["clauses"] is None:
    st.markdown("### 📤 Select Contract Document")
    st.markdown("Upload a **PDF** or **DOCX** contract to extract, classify, summarize, and evaluate risk across all clauses.")

    uploaded_file = st.file_uploader(
        "Upload PDF or DOCX contract file",
        type=["pdf", "docx"],
        key="contract_uploader"
    )

    if uploaded_file is not None:
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_btn = st.button("🚀 Analyze Contract Now", type="primary", use_container_width=True)

        if analyze_btn:
            suffix = ".pdf" if uploaded_file.name.lower().endswith(".pdf") else ".docx"
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded_file.getvalue())
                tmp_path = tmp.name

            with st.spinner("Processing contract through ClauseWise pipeline..."):
                try:
                    clauses = process_document(tmp_path)
                    st.session_state["clauses"] = clauses
                    st.session_state["filename"] = uploaded_file.name
                    st.rerun()
                except Exception as e:
                    st.error(f"Error processing document: {e}")
                finally:
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)

# ANALYSIS RESULTS PAGE
else:
    clauses = st.session_state["clauses"]
    filename = st.session_state.get("filename", "Contract")

    st.sidebar.button("🔄 Upload New Contract", on_click=reset_analysis, use_container_width=True)
    st.sidebar.markdown("---")

    # Filters
    selected_risks = st.sidebar.multiselect(
        "Filter by Risk Tag",
        options=["High", "Medium", "Low"],
        default=["High", "Medium", "Low"]
    )
    search_query = st.sidebar.text_input("🔍 Search clause text", "")

    # Summary Metrics Bar
    high_count = sum(1 for c in clauses if c.get("risk_level") == "High")
    med_count = sum(1 for c in clauses if c.get("risk_level") == "Medium")
    low_count = sum(1 for c in clauses if c.get("risk_level") == "Low")

    st.success(f"Processed **{len(clauses)} clauses** from contract file: `{filename}`")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Clauses", len(clauses))
    m2.metric("High Risk Clauses", high_count)
    m3.metric("Medium Risk Clauses", med_count)
    m4.metric("Low Risk Clauses", low_count)

    st.markdown("---")

    # Download Buttons (PDF & CSV)
    st.subheader("📥 Export Contract Analysis Report")
    d_col1, d_col2 = st.columns(2)

    with d_col1:
        # Generate PDF Report
        try:
            pdf_bytes = generate_contract_pdf_report(filename, clauses)
            st.download_button(
                label="📄 Download PDF Analysis Report (Recommended)",
                data=pdf_bytes,
                file_name=f"{os.path.splitext(filename)[0]}_ClauseWise_Analysis.pdf",
                mime="application/pdf",
                use_container_width=True,
                type="primary"
            )
        except Exception as pdf_err:
            st.error(f"Could not generate PDF: {pdf_err}")

    with d_col2:
        # CSV Fallback
        df = pd.DataFrame([{
            "Clause ID": c.get("clause_id"),
            "Generated Title": c.get("title"),
            "Category Label": c.get("label"),
            "Original Clause": c.get("text"),
            "Plain-English Summary": c.get("summary"),
            "Risk Tag": c.get("risk_level"),
            "Risk Score (0-100)": c.get("risk_score"),
            "Risk Rationale": c.get("risk_analysis"),
            "Practical Effect": c.get("effect"),
            "Actionable Recommendation": c.get("recommendation")
        } for c in clauses])

        st.download_button(
            label="📊 Download CSV Data Export",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=f"{os.path.splitext(filename)[0]}_Analysis.csv",
            mime="text/csv",
            use_container_width=True
        )

    st.markdown("---")
    st.subheader("📋 Detailed Clause Breakdown")

    # Filter clauses
    filtered_clauses = [
        c for c in clauses
        if c.get("risk_level") in selected_risks
        and (not search_query or search_query.lower() in c.get("text", "").lower() or search_query.lower() in c.get("summary", "").lower())
    ]

    if not filtered_clauses:
        st.info("No clauses found matching your filter criteria.")
    else:
        for idx, c in enumerate(filtered_clauses, start=1):
            risk = c.get("risk_level", "Low")
            score = c.get("risk_score", 50)
            badge_class = "badge-high" if risk == "High" else ("badge-med" if risk == "Medium" else "badge-low")

            # Simple 1-liner Title Header generated by model
            title_text = c.get("title") or c.get("header") or f"Clause {idx}"
            label = c.get("label", "General")

            st.markdown(f"### Clause {c.get('clause_id', idx)}: {title_text}")
            st.markdown(f"**Category:** `{label}` &nbsp;|&nbsp; **Risk Tag:** <span class='{badge_class}'>{risk} Risk Tag ({score}/100)</span>", unsafe_allow_html=True)

            c_col1, c_col2 = st.columns([1, 1])

            with c_col1:
                st.markdown("<div class='section-label'>1. Original Clause Text</div>", unsafe_allow_html=True)
                st.info(c.get("text", ""))

                ents = c.get("entities", {})
                if any(ents.values()):
                    st.markdown("**Entities & Roles Identified:**")
                    st.json(ents)

            with c_col2:
                st.markdown("<div class='section-label'>2. Plain-English Summary (Comprehensive)</div>", unsafe_allow_html=True)
                st.success(c.get("summary", "N/A"))

            e_col1, e_col2 = st.columns([1, 1])
            with e_col1:
                st.markdown("<div class='section-label'>3. Risk Tag & Rationale</div>", unsafe_allow_html=True)
                st.write(f"• **Score:** `{score}/100` ({risk} Risk)")
                st.write(f"• **Rationale:** {c.get('risk_analysis', 'N/A')}")

            with e_col2:
                st.markdown("<div class='section-label'>4. Practical Effect & Actionable Recommendation</div>", unsafe_allow_html=True)
                st.write(f"• **Practical Effect:** {c.get('effect', 'N/A')}")
                st.write(f"• **Recommendation:** {c.get('recommendation', 'N/A')}")

            st.markdown("---")
