import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Case Activity: Velocity vs. Vault",
    page_icon="📦",
    layout="wide"
)

# --- CASE DATA (HARDCODED FROM CASE STUDY) ---
CASE_DATA = {
    "HUL": {
        "COGS": 29990,  # Annual Demand (D)
        "Inventory": 4140, # Average Inventory (I)
        "Type": "Synthetic/Continuous"
    },
    "Dabur": {
        "COGS": 6520,   # Annual Demand (D)
        "Inventory": 1990, # Average Inventory (I)
        "Type": "Natural/Seasonal"
    }
}

# --- SIDEBAR: CONTEXT ---
with st.sidebar:
    st.header("Case Context")
    st.info("Protagonist: **Aditi Verma**, Zenith Capital")
    st.markdown("""
    **The Dilemma:**
    * **HUL** turns inventory 7x a year (Efficiency).
    * **Dabur** turns inventory 3x a year (Resilience).
    
    **Task:**
    Use this tool to determine if Dabur's high inventory is 'fat' to be trimmed or a 'strategic vault' to be protected.
    """)
    
    st.divider()
    st.subheader("Global Settings")
    holding_cost_pct = st.slider("Assumed Holding Cost (%)", 10, 40, 25, 5) / 100

# --- MAIN TITLE ---
st.title("📦 The Velocity vs. The Vault: Interactive Case Analysis")
st.markdown("### Analyzing Inventory Strategies: HUL vs. Dabur India (FY2024)")

# --- TABS FOR ACTIVITY STAGES ---
tab1, tab2, tab3 = st.tabs(["1️⃣ The Baseline Analysis", "2️⃣ Simulation: The Efficiency Trap", "3️⃣ EOQ Detective"])

# ==========================================
# TAB 1: THE BASELINE (VISUALIZING THE GAP)
# ==========================================
with tab1:
    st.header("Step 1: The Inventory Gap")
    st.write("First, let's visualize the operational difference between the two giants.")

    # Calculate Metrics dynamically
    col1, col2 = st.columns(2)
    
    metrics = []
    
    for company, data in CASE_DATA.items():
        turnover = data["COGS"] / data["Inventory"]
        days_inv = 365 / turnover
        holding_cost = data["Inventory"] * holding_cost_pct
        
        metrics.append({
            "Company": company,
            "Inventory (Cr)": data["Inventory"],
            "Days of Inventory": days_inv,
            "Holding Cost (Cr)": holding_cost
        })

        with col1 if company == "HUL" else col2:
            st.subheader(f"{company} ({data['Type']})")
            st.metric("Annual Demand (COGS)", f"₹{data['COGS']:,} Cr")
            st.metric("Avg Inventory Held", f"₹{data['Inventory']:,} Cr")
            st.metric("Inventory Turnover", f"{turnover:.2f}x")
            st.metric("Days of Inventory", f"{days_inv:.1f} Days", 
                      delta=f"-{111 - 50} Days" if company == "HUL" else None)

    # Visualization
    df_metrics = pd.DataFrame(metrics)
    
    fig = px.bar(df_metrics, x="Company", y="Days of Inventory", 
                 color="Company", title="Days Sales of Inventory (DSI)",
                 text_auto='.1f', color_discrete_map={"HUL": "#636EFA", "Dabur": "#EF553B"})
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.warning(f"**Observation:** Dabur holds inventory for **{metrics[1]['Days of Inventory'] - metrics[0]['Days of Inventory']:.0f} days longer** than HUL. At a {holding_cost_pct*100}% holding cost, Dabur spends ₹{metrics[1]['Holding Cost (Cr)']:.0f} Cr annually just to store goods.")

# ==========================================
# TAB 2: THE SIMULATION (THE "WHAT IF")
# ==========================================
with tab2:
    st.header("Step 2: The Efficiency Trap Simulation")
    st.markdown("""
    **Scenario:** The Investment Committee asks: *"Why can't Dabur just copy HUL? If they reduce inventory to 50 days, think of the cash they would free up!"*
    
    Use the slider below to reduce Dabur's inventory days and see the financial impact.
    """)

    # Slider for simulation
    target_days = st.slider("🎯 Set Target Inventory Days for Dabur:", min_value=30, max_value=120, value=111)

    # Calculations
    dabur_cogs = CASE_DATA["Dabur"]["COGS"]
    current_inv = CASE_DATA["Dabur"]["Inventory"]
    
    new_inventory_level = (target_days / 365) * dabur_cogs
    cash_freed = current_inv - new_inventory_level
    holding_cost_savings = cash_freed * holding_cost_pct

    # Display Results
    c1, c2, c3 = st.columns(3)
    c1.metric("New Inventory Level", f"₹{new_inventory_level:.0f} Cr")
    c2.metric("Cash Freed Up (Working Capital)", f"₹{cash_freed:.0f} Cr", delta_color="normal")
    c3.metric("Annual Profit Impact (Savings)", f"₹{holding_cost_savings:.0f} Cr", delta_color="normal")

    st.divider()

    # THE REALITY CHECK (The "Trap")
    st.subheader("⚠️ The Operational Reality Check")
    
    # Logic for the "Trap"
    amla_harvest_window = 90 # days between harvest and stockout risk
    
    if target_days < amla_harvest_window:
        st.error(f"""
        🚨 **CRITICAL RISK ALERT: STOCKOUT IMMINENT** 🚨
        
        You have reduced inventory to **{target_days} days**.
        
        * **The Problem:** Dabur's core ingredient, **Amla (Indian Gooseberry)**, is harvested only in Winter (Dec-Feb).
        * **The Gap:** There are roughly **{amla_harvest_window} days** between the end of the harvest supply and the start of the peak flu season (September).
        * **Result:** By optimizing for finance, you have broken the supply chain. You have no raw material to make Chyawanprash when demand peaks.
        
        **Financial Consequence:** Lost sales and brand damage will likely exceed the ₹{holding_cost_savings:.0f} Cr savings.
        """)
    else:
        st.success(f"""
        ✅ **Safe Zone (Strategic Buffer)**
        
        At **{target_days} days**, Dabur maintains enough stock to bridge the gap between harvests. 
        The high inventory is not inefficiency; it is a **Strategic Vault** against nature's seasonality.
        """)

# ==========================================
# TAB 3: EOQ DETECTIVE (REVERSE ENGINEERING)
# ==========================================
with tab3:
    st.header("Step 3: Reverse Engineering the 'Setup Cost'")
    st.markdown("""
    According to EOQ theory, companies optimize batch sizes ($Q$) based on their Setup Costs ($S$).
    Let's calculate the **Implied Setup Cost** for both companies.
    
    $$ S = \\frac{Q^2 \\times H}{2 \\times D} $$
    
    *Where $Q = 2 \\times Avg Inventory$ (assuming average inventory is half a batch)*
    """)

    if st.button("🧮 Calculate Implied Setup Costs"):
        results = []
        for company, data in CASE_DATA.items():
            D = data["COGS"]
            I = data["Inventory"]
            Q = 2 * I  # Implied Batch Size
            H_val = holding_cost_pct # As a percentage, relative to value
            
            # Formula: S = (Q^2 * h) / (2 * D)  <-- Simplified for Value-based calc
            # Note: This gives S in Rupees per order implied by the current inventory level
            S = (Q**2 * holding_cost_pct) / (2 * D)
            
            results.append({
                "Company": company,
                "Implied Batch Size (Q)": f"₹{Q:,} Cr",
                "Implied Setup Cost (S)": f"₹{S:.0f} Cr"
            })
        
        st.table(pd.DataFrame(results))
        
        st.markdown("""
        ### 🕵️‍♀️ Aditi's Insight:
        * **HUL's Setup Cost (₹285 Cr):** Reflects high-volume industrial contracts.
        * **Dabur's Setup Cost (₹303 Cr):** Surprisingly higher than HUL! 
        
        **Why is Dabur's 'Setup' so expensive?**
        It's not an administrative cost. It represents the massive logistical effort of mobilizing farmers during **Harvest Season**. 
        Dabur treats the entire year as **One Giant Batch** because the "Setup" (Nature's Harvest) happens only once.
        """)

# --- FOOTER ---
st.divider()
st.caption("Activity designed for IIM Sirmaur Case Study: 'The Velocity and the Vault' | Concept by Manish Sarkhel")
