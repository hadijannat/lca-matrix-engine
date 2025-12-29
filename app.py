import streamlit as st
import json
import pandas as pd
from src.engine import LCAModel
from src.viz import plot_technosphere

# Page Configuration
st.set_page_config(
    page_title="Matrix LCA Solver",
    page_icon="⛓️",
    layout="wide"
)

# Custom CSS for premium aesthetics
st.markdown("""
<style>
    .stMetric {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #0f3460;
    }
    .stMetric label {
        color: #e94560 !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #00fff5 !important;
    }
</style>
""", unsafe_allow_html=True)

# Load Data
@st.cache_data
def load_database():
    with open('data/database.json') as f:
        return json.load(f)

raw_data = load_database()

# Header
st.title("⛓️ Matrix-Based LCA Engine")
st.markdown("""
Solves $g = B \\cdot A^{-1} \\cdot f$ for **circular supply chains** using the Heijungs Matrix Method.

> *This engine automatically resolves feedback loops (e.g., Steel requires Electricity, Electricity requires Steel) 
> that iterative calculators cannot handle efficiently.*
""")

st.divider()

# --- Sidebar: Scenario Settings ---
st.sidebar.header("🎛️ Scenario Settings")

demand = st.sidebar.number_input(
    "Demand (Cars)",
    min_value=1,
    max_value=1000,
    value=1,
    help="Number of cars to produce"
)

st.sidebar.subheader("⚡ Sensitivity Analysis")

eff = st.sidebar.slider(
    "Grid Efficiency (%)",
    min_value=50,
    max_value=150,
    value=100,
    help="Adjusts how much electricity the Car Assembly consumes"
) / 100.0

st.sidebar.caption("""
**How it works:** 
- 100% = baseline consumption
- <100% = less efficient grid (more electricity needed)
- >100% = more efficient grid (less electricity needed)
""")

# Display matrix info
st.sidebar.divider()
st.sidebar.subheader("📊 System Info")
st.sidebar.info(f"""
**Activities:** {len(raw_data['activities'])}  
**Products:** {len(raw_data['products'])}  
**Env. Flows:** {len(raw_data['flows'])}
""")

# --- Real-Time Calculation ---
# 1. Deep Copy Data (Prevent mutation of original)
data = json.loads(json.dumps(raw_data))

# 2. Modify Matrix A (Sensitivity Analysis)
# Electricity (Row 2) into Assembly (Col 0). Base is -2000.
data["A_matrix"][2][0] = -2000.0 * (1 / eff)

# 3. Solve
model = LCAModel(data)
s, g = model.solve([demand, 0, 0])

# --- Display Results ---
st.subheader("📈 Results")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="🌍 Total CO₂ Footprint",
        value=f"{g[0]:,.2f} kg",
        delta="Scope 1-3"
    )

with col2:
    st.metric(
        label="💨 Total Methane",
        value=f"{g[1]:,.4f} kg",
        delta=None
    )

with col3:
    st.metric(
        label="🔧 Total Activity",
        value=f"{sum(s):,.2f}",
        delta="Scaled Units"
    )

st.divider()

# --- Tabs for Visualizations ---
tab1, tab2, tab3 = st.tabs(["🌊 Supply Chain Flow", "📊 Activity Levels", "🔢 Raw Data"])

with tab1:
    st.plotly_chart(plot_technosphere(model, s), use_container_width=True)
    st.caption("**Reading the diagram:** Teal nodes are Products, Red nodes are Activities. "
               "Flows show material/energy movement through the supply chain.")

with tab2:
    activity_df = pd.DataFrame({
        "Activity": data["activities"],
        "Scaling Factor": s
    }).set_index("Activity")
    
    st.bar_chart(activity_df, color="#FF6B6B")
    
    st.dataframe(
        activity_df.style.format({"Scaling Factor": "{:,.4f}"}),
        use_container_width=True
    )

with tab3:
    col_a, col_b = st.columns(2)
    
    with col_a:
        st.markdown("**Technosphere Matrix (A)**")
        a_df = pd.DataFrame(
            data["A_matrix"],
            index=data["products"],
            columns=data["activities"]
        )
        st.dataframe(a_df, use_container_width=True)
    
    with col_b:
        st.markdown("**Biosphere Matrix (B)**")
        b_df = pd.DataFrame(
            data["B_matrix"],
            index=data["flows"],
            columns=data["activities"]
        )
        st.dataframe(b_df, use_container_width=True)

# Footer
st.divider()
st.markdown("""
<div style='text-align: center; color: #666;'>
    <small>Built with the <b>Heijungs Matrix Method</b> • 
    Powered by NumPy & Streamlit</small>
</div>
""", unsafe_allow_html=True)
