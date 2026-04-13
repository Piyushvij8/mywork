import streamlit as st
import pandas as pd

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="TBGD – Tuberculosis Gene Database",
    page_icon="🧬",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  /* Header banner */
  .banner {
    background: linear-gradient(135deg, #1a6b3a 0%, #0d4a28 100%);
    padding: 2rem 1rem;
    border-radius: 10px;
    text-align: center;
    margin-bottom: 1.5rem;
  }
  .banner h1 {
    color: white;
    font-size: 2.4rem;
    font-weight: 800;
    margin: 0;
    letter-spacing: 1px;
  }
  .banner p {
    color: #a8d5b5;
    font-size: 1rem;
    margin-top: 0.4rem;
  }

  /* Stat cards */
  .stat-card {
    background: #f0f7f2;
    border-left: 5px solid #1a6b3a;
    border-radius: 8px;
    padding: 1rem 1.5rem;
    margin-bottom: 1rem;
  }
  .stat-card h2 { color: #1a6b3a; font-size: 2rem; margin: 0; }
  .stat-card p  { color: #555; margin: 0; font-size: 0.9rem; }

  /* Table tweaks */
  .stDataFrame { border-radius: 8px; overflow: hidden; }

  /* Tab styling */
  .stTabs [data-baseweb="tab"] { font-size: 1rem; font-weight: 600; }
  .stTabs [aria-selected="true"] { color: #1a6b3a !important; border-bottom-color: #1a6b3a !important; }

  /* Info box */
  .info-box {
    background: #e8f5ec;
    border: 1px solid #a8d5b5;
    border-radius: 8px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 1.5rem;
    font-size: 0.97rem;
    color: #1a3d24;
  }
</style>
""", unsafe_allow_html=True)

# ── Load & process data ───────────────────────────────────────────────────────
@st.cache_data
def load_data():
    df_raw = pd.read_excel("data.xlsx", sheet_name="cleaned")

    gene_cols  = [c for c in df_raw.columns if c.startswith("Gene name")]
    entrez_cols = [c for c in df_raw.columns if c.startswith("Entrez gene ID")]

    rows = []
    for _, row in df_raw.iterrows():
        pmid = str(int(row["PMID"])) if pd.notna(row["PMID"]) else ""
        pub_link = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else ""
        seen = set()
        for g_col, e_col in zip(gene_cols, entrez_cols):
            gene  = str(row[g_col]).strip() if pd.notna(row[g_col]) else ""
            entrez = str(row[e_col]).strip() if pd.notna(row[e_col]) else ""
            if gene and gene != "nan" and gene not in seen:
                seen.add(gene)
                rows.append({
                    "Gene Name": gene,
                    "Entrez Gene ID": entrez if entrez != "nan" else "—",
                    "PMID": pmid,
                    "PubMed Link": pub_link,
                })

    return pd.DataFrame(rows)

df = load_data()

# ── Banner ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="banner">
  <h1>🧬 TBGD – Tuberculosis Gene Database</h1>
  <p>A curated resource of genes implicated in Tuberculosis (TB) pathogenesis</p>
</div>
""", unsafe_allow_html=True)

# ── Navigation tabs ───────────────────────────────────────────────────────────
tab_home, tab_genes, tab_pmid, tab_about = st.tabs(
    ["🏠 Home", "🔬 Gene Browser", "📄 Browse by Publication", "ℹ️ About"]
)

# ═══════════════════════════════════════════════════════════════════
# HOME TAB
# ═══════════════════════════════════════════════════════════════════
with tab_home:
    # Stats row
    total_genes  = df["Gene Name"].nunique()
    total_papers = df["PMID"].nunique()
    total_entries = len(df)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""<div class="stat-card"><h2>{total_genes}</h2><p>Unique Genes</p></div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""<div class="stat-card"><h2>{total_papers}</h2><p>Research Publications</p></div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""<div class="stat-card"><h2>{total_entries}</h2><p>Total Gene–Paper Associations</p></div>""", unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
    <b>Welcome to TBGD</b> – a comprehensive database of genes implicated in Tuberculosis (TB).
    This resource provides curated information on genes involved in TB pathogenesis,
    host–pathogen interactions, immune evasion, and disease progression.
    Each entry is linked to its source PubMed publication for full traceability.
    <br><br>
    Use the <b>Gene Browser</b> tab to search and filter genes, or
    <b>Browse by Publication</b> to explore all genes from a specific paper.
    </div>
    """, unsafe_allow_html=True)

    # Quick search on home page
    st.subheader("🔍 Quick Gene Search")
    q = st.text_input("Type a gene name (e.g. PI3K, AKT, TNF-alpha):", key="home_search")
    if q:
        results = df[df["Gene Name"].str.contains(q, case=False, na=False)]
        if results.empty:
            st.warning(f"No genes found matching **{q}**.")
        else:
            st.success(f"Found **{len(results)}** result(s) for **{q}**")
            # Make clickable PubMed links
            results_display = results.copy()
            results_display["PubMed"] = results_display["PubMed Link"].apply(
                lambda x: f'<a href="{x}" target="_blank">PMID {results_display.loc[results_display["PubMed Link"]==x, "PMID"].values[0]}</a>' if x else ""
            )
            st.dataframe(
                results[["Gene Name", "Entrez Gene ID", "PMID"]],
                use_container_width=True,
                hide_index=True,
            )

# ═══════════════════════════════════════════════════════════════════
# GENE BROWSER TAB
# ═══════════════════════════════════════════════════════════════════
with tab_genes:
    st.subheader("🔬 Gene Browser")
    st.caption(f"Showing all {len(df)} gene–publication associations. Search or filter below.")

    col1, col2 = st.columns([3, 1])
    with col1:
        search = st.text_input("Search gene name:", placeholder="e.g. AKT, TNF, miR-125a", key="gene_search")
    with col2:
        sort_col = st.selectbox("Sort by:", ["Gene Name", "PMID", "Entrez Gene ID"])

    filtered = df.copy()
    if search:
        filtered = filtered[filtered["Gene Name"].str.contains(search, case=False, na=False)]

    filtered = filtered.sort_values(sort_col).reset_index(drop=True)

    st.markdown(f"**{len(filtered)} entries**")

    # Display table with PubMed links as clickable column
    display_df = filtered[["Gene Name", "Entrez Gene ID", "PMID"]].copy()
    display_df["PubMed"] = filtered["PubMed Link"].apply(
        lambda x: x if x else ""
    )

    st.dataframe(
        display_df[["Gene Name", "Entrez Gene ID", "PMID"]],
        use_container_width=True,
        hide_index=True,
        column_config={
            "Gene Name": st.column_config.TextColumn("Gene Name", width="medium"),
            "Entrez Gene ID": st.column_config.TextColumn("Entrez Gene ID", width="medium"),
            "PMID": st.column_config.LinkColumn(
                "PubMed Publication",
                display_text=r"(.*)",
                help="Click to open on PubMed",
            ),
        }
    )

    # Download button
    csv = filtered[["Gene Name", "Entrez Gene ID", "PMID"]].to_csv(index=False)
    st.download_button(
        "⬇️ Download as CSV",
        data=csv,
        file_name="tb_genes.csv",
        mime="text/csv",
    )

# ═══════════════════════════════════════════════════════════════════
# BROWSE BY PUBLICATION TAB
# ═══════════════════════════════════════════════════════════════════
with tab_pmid:
    st.subheader("📄 Browse by Publication (PMID)")

    all_pmids = sorted(df["PMID"].unique())
    selected_pmid = st.selectbox(
        "Select a PMID:",
        all_pmids,
        format_func=lambda x: f"PMID {x}"
    )

    paper_genes = df[df["PMID"] == selected_pmid].reset_index(drop=True)

    pubmed_url = f"https://pubmed.ncbi.nlm.nih.gov/{selected_pmid}/"
    st.markdown(f"🔗 [View on PubMed →]({pubmed_url})")
    st.markdown(f"**{len(paper_genes)} genes** reported in this publication:")

    st.dataframe(
        paper_genes[["Gene Name", "Entrez Gene ID"]],
        use_container_width=True,
        hide_index=True,
    )

    # Gene badges
    st.markdown("**Genes at a glance:**")
    badge_html = " ".join([
        f'<span style="background:#1a6b3a;color:white;padding:4px 10px;border-radius:20px;margin:3px;display:inline-block;font-size:0.85rem">{g}</span>'
        for g in paper_genes["Gene Name"].tolist()
    ])
    st.markdown(badge_html, unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════
# ABOUT TAB
# ═══════════════════════════════════════════════════════════════════
with tab_about:
    st.subheader("ℹ️ About TBGD")
    st.markdown("""
    **TBGD (Tuberculosis Gene Database)** is a curated resource providing integrated
    information on genes implicated in Tuberculosis pathogenesis and host-pathogen interactions.

    ---
    ### 📊 Data Sources
    - Gene associations are derived from peer-reviewed publications indexed in **PubMed**
    - Each entry includes the **Entrez Gene ID** for cross-referencing with NCBI databases
    - All PMIDs link directly to the original publication on PubMed

    ### 🔬 How to Use
    - **Gene Browser**: Search any gene name and download filtered results as CSV
    - **Browse by Publication**: Select any PMID to see all genes from that paper
    - **Quick Search** on the Home tab for fast lookups

    ### 📬 Contact
    For queries or to contribute data, please contact the database administrators.

    ---
    *Built with [Streamlit](https://streamlit.io) · Data from PubMed-indexed TB research*
    """)

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<center style='color:#888;font-size:0.85rem'>TBGD – Tuberculosis Gene Database · Built with Streamlit</center>",
    unsafe_allow_html=True
)
