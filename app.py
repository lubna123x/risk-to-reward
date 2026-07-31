from __future__ import annotations
import math
import base64
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, Tuple
import streamlit as st

# =============================================================================
# PAGE CONFIG & CUSTOM THEME
# =============================================================================

st.set_page_config(
    page_title="Smart Futures Calculator",
    layout="wide",
    initial_sidebar_state="auto",
)

# Custom CSS – Dark MEXC-inspired theme
CUSTOM_CSS = """
<style>
    /* Main background */
    .stApp{
    background:#FFFFFF;
    color:#1F3D7A;
}

    /* Sidebar */
    section[data-testid="stSidebar"]{
    background:#FFFFFF !important;
    border-right:1px solid #D9E8FF;
}
    section[data-testid="stSidebar"] * {
        color: #1F3D7A !important;
    }

    /* Headers */
    h1, h2, h3, h4 {
        color: #2454FF !important;
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }
#     [data-testid="stSidebar"] button {
#     pointer-events: none !important;
# }

[data-testid="stSidebar"] img {
    pointer-events: none !important;
}

    /* Metric cards */
    div[data-testid="stMetric"] {

    background:#FFFFFF;

    border:1px solid #D8E9FF;

    border-radius:16px;

    padding:18px;

    box-shadow:
    0 10px 25px rgba(36,84,255,.08);

}

    /* Buttons */
.stButton > button {
    background-color: #2454FF !important;
    color: white !important;
    border: 1px solid #D8E6F7 !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 1.05rem !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.25s ease;
}

/* Force text color */
.stButton > button p,
.stButton > button span {
    color: white !important;
}

/* Hover */
.stButton > button:hover {
    background: #FFFFFF !important;
    color: #1677FF !important;
    border: 1px solid #7EC8FF !important;
    box-shadow: 0 0 18px rgba(255,255,255,0.6);
}

.stButton > button:hover p,
.stButton > button:hover span {
    color: #2F8DFF !important;
}

    /* Input fields */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div {
        background:white !important;

color:#2454FF !important;

border:1px solid #C9DBFF !important;

border-radius:12px !important;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background-color: #1A1A1A !important;
        border-radius: 8px !important;
        color: #FFFFFF !important;
    }

    /* Progress bars */
    .stProgress > div > div > div > div {
        background-color: #7EC8FF;
    }

    /* Success / Warning / Error boxes */
    .stAlert {
        border-radius: 10px;
    }

    /* Custom cards */
    .custom-card{

background:#FFFFFF;

border:1px solid #DCE8FF;

border-radius:18px;

padding:22px;

box-shadow:
0 8px 25px rgba(36,84,255,.08);

}
    

    .rr-big {
        font-size: 2.8rem;
        font-weight: 800;
        text-align: center;
        margin: 10px 0;
    }

    .health-good {
        color: #00C853;
        font-size: 1.4rem;
        font-weight: 700;
    }

    .health-bad {
        color: #FF5252;
        font-size: 1.4rem;
        font-weight: 700;
    }
    

    .summary-box {
        background:#FFFFFF;

border-left:5px solid #2454FF;

border:1px solid #DCE9FF;

box-shadow:
0 8px 25px rgba(36,84,255,.08);
    }

    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    .block-container {
    padding-top: 1rem !important;
}

.logo-container {
    display:flex;
    justify-content:center;
    align-items:center;
    margin-bottom:20px;
}

.logo-img {
    width:90px;
    height:90px;
    border-radius:50%;
    object-fit:cover;

    border:3px solid #2454FF;
    padding:5px;
    background:#FFFFFF;

    box-shadow:
        0 0 18px rgba(36,84,255,0.30);

    animation:logoGlow 3s ease-in-out infinite;
}

@keyframes logoGlow {

    0% {
        box-shadow:0 0 10px rgba(36,84,255,0.25);
        transform:scale(1);
    }

    50% {
        box-shadow:
            0 0 25px rgba(36,84,255,0.55),
            0 0 45px rgba(36,84,255,0.25);
        transform:scale(1.04);
    }

    100% {
        box-shadow:0 0 10px rgba(36,84,255,0.25);
        transform:scale(1);
    }
}
.sidebar-card{
    background: linear-gradient(135deg, #2454FF 0%, #3A73FF 100%);
    border-radius:10px;
    padding:10px 14px;
    text-align:center;
    margin-bottom:12px;

    box-shadow:
        0 6px 16px rgba(36,84,255,0.18);
}

.sidebar-card h3{
    color:#FFFFFF !important;
    margin:0;
    font-size:17px;
    font-weight:600;
    letter-spacing:0.3px;
}

div[data-testid="stMetric"] label{

color:#7A8FBF !important;

font-size:.85rem;

font-weight:600;

}

div[data-testid="stMetricValue"]{

color:#2454FF !important;

font-weight:700;

font-size:1.6rem;

}

</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# =============================================================================
# DATA MODELS
# =============================================================================

@dataclass
class TradeInput:
    pair: str
    direction: str          # "Long" or "Short"
    entry: float
    stop_loss: float
    take_profit: float
    margin: float
    leverage: float
    maker_fee: float = 0.0002   # 0.02%
    taker_fee: float = 0.0006   # 0.06%


@dataclass
class TradeResult:
    position_size_usdt: float
    position_size_coin: float
    used_margin: float
    leverage: float
    sl_distance_pct: float
    tp_distance_pct: float
    max_loss_usdt: float
    max_profit_usdt: float
    risk_pct: float
    reward_pct: float
    risk_reward_ratio: float
    roi_tp: float
    roi_sl: float
    liquidation_price: float
    distance_to_liq_pct: float
    entry_fee: float
    exit_fee_tp: float
    exit_fee_sl: float
    total_fees_tp: float
    total_fees_sl: float
    net_profit_after_fees: float
    net_loss_including_fees: float


# =============================================================================
# VALIDATION
# =============================================================================

def validate_inputs(
    entry: float,
    stop_loss: float,
    take_profit: float,
    margin: float,
    leverage: float,
    direction: str,
) -> Tuple[bool, Optional[str]]:
    """Validate all trade inputs. Returns (is_valid, error_message)."""
    if entry <= 0:
        return False, "Entry price must be greater than zero."
    if stop_loss <= 0:
        return False, "Stop Loss must be greater than zero."
    if take_profit <= 0:
        return False, "Take Profit must be greater than zero."
    if margin <= 0:
        return False, "Margin must be greater than zero."
    if leverage < 1 or leverage > 200:
        return False, "Leverage must be between 1× and 200×."

    if direction == "Long":
        if stop_loss >= entry:
            return False, "For a Long trade, Stop Loss must be below Entry price."
        if take_profit <= entry:
            return False, "For a Long trade, Take Profit must be above Entry price."
    else:  # Short
        if stop_loss <= entry:
            return False, "For a Short trade, Stop Loss must be above Entry price."
        if take_profit >= entry:
            return False, "For a Short trade, Take Profit must be below Entry price."

    return True, None


# =============================================================================
# CORE CALCULATIONS
# =============================================================================

def calculate_trade(inp: TradeInput) -> TradeResult:
    """
    Perform all futures calculations for the given trade inputs.
    Uses isolated-margin approximation with a small maintenance margin rate.
    """
    # Position sizing
    position_size_usdt = inp.margin * inp.leverage
    position_size_coin = position_size_usdt / inp.entry
    used_margin = inp.margin

    # Distances
    if inp.direction == "Long":
        sl_distance_pct = (inp.entry - inp.stop_loss) / inp.entry * 100
        tp_distance_pct = (inp.take_profit - inp.entry) / inp.entry * 100
        max_loss_usdt = (inp.entry - inp.stop_loss) / inp.entry * position_size_usdt
        max_profit_usdt = (inp.take_profit - inp.entry) / inp.entry * position_size_usdt
    else:  # Short
        sl_distance_pct = (inp.stop_loss - inp.entry) / inp.entry * 100
        tp_distance_pct = (inp.entry - inp.take_profit) / inp.entry * 100
        max_loss_usdt = (inp.stop_loss - inp.entry) / inp.entry * position_size_usdt
        max_profit_usdt = (inp.entry - inp.take_profit) / inp.entry * position_size_usdt

    # Risk / Reward
    risk_pct = (max_loss_usdt / inp.margin) * 100
    reward_pct = (max_profit_usdt / inp.margin) * 100
    risk_reward_ratio = max_profit_usdt / max_loss_usdt if max_loss_usdt > 0 else 0.0

    # ROI
    roi_tp = (max_profit_usdt / inp.margin) * 100
    roi_sl = -(max_loss_usdt / inp.margin) * 100

    # Liquidation estimate (isolated margin, approx MMR = 0.5%)
    mmr = 0.005
    if inp.direction == "Long":
        liquidation_price = inp.entry * (1 - (1 / inp.leverage) + mmr)
    else:
        liquidation_price = inp.entry * (1 + (1 / inp.leverage) - mmr)

    # Ensure liquidation is on the correct side
    if inp.direction == "Long" and liquidation_price >= inp.entry:
        liquidation_price = inp.entry * (1 - 1 / inp.leverage)
    if inp.direction == "Short" and liquidation_price <= inp.entry:
        liquidation_price = inp.entry * (1 + 1 / inp.leverage)

    distance_to_liq_pct = abs(inp.entry - liquidation_price) / inp.entry * 100

    # Fees (assume taker on entry + exit for conservatism)
    entry_fee = position_size_usdt * inp.taker_fee
    exit_fee_tp = (position_size_usdt + max_profit_usdt) * inp.taker_fee
    exit_fee_sl = (position_size_usdt - max_loss_usdt) * inp.taker_fee
    total_fees_tp = entry_fee + exit_fee_tp
    total_fees_sl = entry_fee + exit_fee_sl

    net_profit_after_fees = max_profit_usdt - total_fees_tp
    net_loss_including_fees = max_loss_usdt + total_fees_sl

    return TradeResult(
        position_size_usdt=position_size_usdt,
        position_size_coin=position_size_coin,
        used_margin=used_margin,
        leverage=inp.leverage,
        sl_distance_pct=sl_distance_pct,
        tp_distance_pct=tp_distance_pct,
        max_loss_usdt=max_loss_usdt,
        max_profit_usdt=max_profit_usdt,
        risk_pct=risk_pct,
        reward_pct=reward_pct,
        risk_reward_ratio=risk_reward_ratio,
        roi_tp=roi_tp,
        roi_sl=roi_sl,
        liquidation_price=liquidation_price,
        distance_to_liq_pct=distance_to_liq_pct,
        entry_fee=entry_fee,
        exit_fee_tp=exit_fee_tp,
        exit_fee_sl=exit_fee_sl,
        total_fees_tp=total_fees_tp,
        total_fees_sl=total_fees_sl,
        net_profit_after_fees=net_profit_after_fees,
        net_loss_including_fees=net_loss_including_fees,
    )


# =============================================================================
# HELPER FORMATTERS
# =============================================================================

def fmt(value: float, decimals: int = 2, prefix: str = "", suffix: str = "") -> str:
    """Intelligent number formatting."""
    if abs(value) >= 1000:
        return f"{prefix}{value:,.{decimals}f}{suffix}"
    if abs(value) < 0.01 and value != 0:
        return f"{prefix}{value:.6f}{suffix}"
    return f"{prefix}{value:.{decimals}f}{suffix}"


def get_rr_color(rr: float) -> str:
    if rr >= 2.0:
        return "#00C853"
    if rr >= 1.0:
        return "#FFC107"
    return "#FF5252"


# =============================================================================
# UI COMPONENTS
# =============================================================================

def render_sidebar() -> Optional[TradeInput]:
    
    """Render the sidebar and return validated TradeInput or None."""
    
    with st.sidebar:
        st.markdown("---")
        st.sidebar.markdown( """
    <div class="logo-container">
        <img src="data:image/png;base64,{}" class="logo-img">
    </div>
    """.format(
        base64.b64encode(open("logo.png", "rb").read()).decode()
    ),
    unsafe_allow_html=True)
        
        st.markdown( """
    <div class= "sidebar-card">
        <h3 >
             Trade Parameters
        </h3>

    </div>
    """,
    unsafe_allow_html=True)
       
        pair = st.text_input("Trading Pair", value="", placeholder="e.g. BTCUSDT")

        direction = st.radio(
            "Trade Direction",
            options=["Long", "Short"],
            horizontal=True,
            index=0,
        )

        st.markdown("#### Price Levels")
        entry = st.number_input("Entry Price", min_value=0.0, value=0.0, step=0.01, format="%.4f")
        stop_loss = st.number_input("Stop Loss", min_value=0.0, value=0.0, step=0.01, format="%.4f")
        take_profit = st.number_input("Take Profit", min_value=0.0, value=0.0, step=0.01, format="%.4f")

        st.markdown("#### Capital & Leverage")
        margin = st.number_input("Margin (USDT)", min_value=0.0, value=100.0, step=1.0, format="%.2f")
        leverage = st.slider("Leverage", min_value=1, max_value=200, value=1, step=1)

        st.markdown("---")
        st.markdown("#### Fee Settings (editable)")
        maker_fee = st.number_input("Maker Fee (%)", min_value=0.0, value=0.02, step=0.01, format="%.3f") / 100
        taker_fee = st.number_input("Taker Fee (%)", min_value=0.0, value=0.08, step=0.01, format="%.3f") / 100

        st.markdown("---")
        calculate = st.button("🚀 CALCULATE TRADE", use_container_width=True, type="primary")

        if not calculate:
            return None

        is_valid, error_msg = validate_inputs(entry, stop_loss, take_profit, margin, leverage, direction)
        if not is_valid:
            st.error(f"⚠️ {error_msg}")
            return None

        return TradeInput(
            pair=pair.upper().strip(),
            direction=direction,
            entry=entry,
            stop_loss=stop_loss,
            take_profit=take_profit,
            margin=margin,
            leverage=float(leverage),
            maker_fee=maker_fee,
            taker_fee=taker_fee,
        )


def render_header():
    st.markdown("---")

def render_results(inp: TradeInput, res: TradeResult):
    """Main results dashboard."""
    # ---------- Risk : Reward Highlight ----------
    rr_color = get_rr_color(res.risk_reward_ratio)
    st.markdown(
    f"""
<div style="
position:relative;
background:#FFFFFF;
border-radius:22px;
padding:30px;
text-align:center;
box-shadow:0 15px 35px rgba(36,84,255,.18);
overflow:hidden;
">

<img
src="data:image/png;base64,{LOGO}"
style="
position:absolute;
left:50%;
top:50%;
transform:translate(-50%,-50%);
width:200px;
opacity:0.18;
pointer-events:none;
user-select:none;
z-index:0;
">

<div style="position:relative;z-index:2;">

<div style="
color:#000000;
font-size:1.35rem;
font-weight:700;
letter-spacing:1px;
">
RISK : REWARD
</div>

<div class="rr-big" style="color:{rr_color};">
1 : {res.risk_reward_ratio:.2f}
</div>

</div>

</div>
""",
unsafe_allow_html=True,
)
#     st.markdown(
#         f"""
#         <div style="
# background:#FFFFFF;
# border-radius:22px;
# padding:30px;
# text-align:center;
# box-shadow:0 15px 35px rgba(36,84,255,.18);
# ">
#             <div style="color:#000000; font-size:1.35rem; font-weight:700; letter-spacing:1px;">RISK : REWARD</div>
#             <div class="rr-big" style="color:{rr_color};">
#                 1 : {res.risk_reward_ratio:.2f}
#             </div>
#         </div>
#         """,
#         unsafe_allow_html=True,
#     )

    # ---------- Metric Cards ----------
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📦 Position")
        st.metric("Position Size (USDT)", fmt(res.position_size_usdt, 2, "", " USDT"))
        st.metric("Position Size (Coin)", fmt(res.position_size_coin, 6))
        st.metric("Used Margin", fmt(res.used_margin, 2, "", " USDT"))
        st.metric("Leverage", f"{res.leverage:.0f}×")

    with col2:
        st.markdown("### ⚠️ Risk")
        st.metric("Maximum Loss", fmt(res.max_loss_usdt, 2, "", " USDT"), delta=f"-{res.risk_pct:.1f}%", delta_color="inverse")
        st.metric("Risk % of Margin", f"{res.risk_pct:.2f}%")
        st.metric("Stop Loss Distance", f"{res.sl_distance_pct:.2f}%")
        st.metric("ROI if Stopped Out", f"{res.roi_sl:.1f}%")

    with col3:
        st.markdown("### 🎯 Reward")
        st.metric("Maximum Profit", fmt(res.max_profit_usdt, 2, "", " USDT"), delta=f"+{res.reward_pct:.1f}%")
        st.metric("Reward % of Margin", f"{res.reward_pct:.2f}%")
        st.metric("Take Profit Distance", f"{res.tp_distance_pct:.2f}%")
        st.metric("ROI if TP Hit", f"{res.roi_tp:.1f}%")

    st.markdown("---")

    # ---------- Beginner Trade Summary ----------
    st.markdown("### 📝 Beginner Trade Summary")
    summary_html = f"""
    <div class="summary-box">
        <strong>{inp.direction} {inp.pair}</strong><br><br>
        Margin: <strong>{fmt(inp.margin, 2)} USDT</strong><br>
        Leverage: <strong>{inp.leverage:.0f}×</strong><br>
        Position Size: <strong>{fmt(res.position_size_usdt, 2)} USDT</strong><br><br>
        Maximum Risk: <strong style="color:#FF5252;">{fmt(res.max_loss_usdt, 2)} USDT</strong><br>
        Potential Profit: <strong style="color:#00C853;">{fmt(res.max_profit_usdt, 2)} USDT</strong><br>
        Risk : Reward → <strong>1 : {res.risk_reward_ratio:.2f}</strong><br>
        Expected ROI (if TP hit): <strong style="color:#00C853;">{res.roi_tp:.1f}%</strong>
    </div>
    """
    st.markdown(summary_html, unsafe_allow_html=True)

    st.markdown("---")


    # ---------- Liquidation ----------
    st.markdown("### 💥 Estimated Liquidation")
    col_l1, col_l2 = st.columns(2)
    with col_l1:
        st.metric("Estimated Liquidation Price", fmt(res.liquidation_price, 4))
    with col_l2:
        st.metric("Distance from Entry", f"{res.distance_to_liq_pct:.2f}%")

    st.info(
        "⚠️ Liquidation is an estimate. Actual liquidation depends on maintenance margin rates, "
        "trading fees, funding rates, and mark price. Always verify on the exchange."
    )

    st.markdown("---")

    # ---------- Fee Calculator ----------
    st.markdown("### 💸 Fee Impact")
    f1, f2, f3 = st.columns(3)
    with f1:
        st.metric("Entry Fee (est.)", fmt(res.entry_fee, 4, "", " USDT"))
        st.metric("Total Fees (TP path)", fmt(res.total_fees_tp, 4, "", " USDT"))
    with f2:
        st.metric("Exit Fee @ TP", fmt(res.exit_fee_tp, 4, "", " USDT"))
        st.metric("Net Profit After Fees", fmt(res.net_profit_after_fees, 2, "", " USDT"))
    with f3:
        st.metric("Exit Fee @ SL", fmt(res.exit_fee_sl, 4, "", " USDT"))
        st.metric("Net Loss Incl. Fees", fmt(res.net_loss_including_fees, 2, "", " USDT"))

    st.markdown("---")

    # ---------- Visual Progress Bars ----------
    st.markdown("### 📊 Visual Overview")

    st.markdown("**Risk % of Margin**")
    st.progress(min(res.risk_pct / 20, 1.0))  # scale to 20% = full bar
    st.caption(f"{res.risk_pct:.1f}% of margin at risk")

    st.markdown("**Reward % of Margin**")
    st.progress(min(res.reward_pct / 50, 1.0))
    st.caption(f"{res.reward_pct:.1f}% potential reward")

    st.markdown("**Distance to Liquidation**")
    st.progress(min(res.distance_to_liq_pct / 20, 1.0))
    st.caption(f"{res.distance_to_liq_pct:.2f}% from entry to estimated liquidation")

    st.markdown("**ROI if Take Profit Hit**")
    st.progress(min(res.roi_tp / 100, 1.0))
    st.caption(f"{res.roi_tp:.1f}% ROI")

def render_tips():
    st.markdown("""
    <div style="
        transform: translateY(20px);
        margin-bottom:20px;
    ">
    <h2 style="
    color:#FFFFFF;
            font-size:26px;
            font-weight:700;
            border-left:4px solid #FF7A00;
            padding-left:14px;
            margin:0;
             ">💡 Tips for Smarter Futures Trading
</h2></div>
    
""", unsafe_allow_html=True)
    

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### ⚡ Position Sizing")
        st.write(
            """
            Calculate your exact:
            
            ✓ Position size  
            ✓ Margin requirement  
            ✓ Leverage exposure  
            ✓ Coin quantity
            """
        )

    with col2:
        st.markdown("### 🎯 Risk & Reward")
        st.write(
            """
            Understand your trade setup:

            ✓ Risk amount  
            ✓ Potential profit  
            ✓ Risk : Reward ratio  
            ✓ Expected ROI
            """
        )

    with col3:
        st.markdown("### 💥 Liquidation Analysis")
        st.write(
            """
            Monitor your futures risk:

            ✓ Estimated liquidation price  
            ✓ Distance from liquidation  
            ✓ Leverage impact  
            ✓ Position safety
            """
        )

    st.markdown("---")

    col4, col5, col6 = st.columns(3)

    with col4:
        st.markdown("### 💰 Fee Calculator")
        st.write(
            """
            Understand the real outcome:

            ✓ Entry fees  
            ✓ Exit fees  
            ✓ Net profit  
            ✓ Net loss after fees
            """
        )

    with col5:
        st.markdown("### 📈 Trade Planning")
        st.write(
            """
            Prepare your trade:

            ✓ Entry planning  
            ✓ Stop loss analysis  
            ✓ Take profit targets  
            ✓ Capital allocation
            """
        )

    with col6:
        st.markdown("### 🛡 Risk Management")
        st.write(
            """
            Build disciplined trading:

            ✓ Control exposure  
            ✓ Avoid excessive leverage  
            ✓ Protect capital  
            ✓ Trade with confidence
            """
        )
    


# =============================================================================
# MAIN APPLICATION
# =============================================================================
with open("logo.png", "rb") as f:
    LOGO = base64.b64encode(f.read()).decode()
def main():
    trade_input = render_sidebar()

    if trade_input is None:
        
       st.markdown(f"""
<div style="
position:relative;
min-height:340px;
background:#FFFFFF;
border:1px solid #DCE8FF;
border-radius:20px;
box-shadow:0 10px 30px rgba(36,84,255,.08);
padding:45px;
text-align:center;
">

<img
src="data:image/png;base64,{LOGO}"
style="
position:absolute;
left:37%;
top:25%;
transform:translate(-50%,-70%);
width:180px;
opacity:0.20;
z-index:0;
pointer-events:none;
user-select:none;
animation:logoGlow 3s ease-in-out infinite;
">

<div style="position:relative; z-index:2;">

<h2 style="color:#2454FF;">
🚀 Ready to Analyse Your Next Trade?
</h2>

<p style="font-size:18px;color:black;">
Make smarter trading decisions before placing your order.<br>
use sidebar to input your trade parameters.
</p>

<hr style="
border:none;
border-top:1px solid #DCE8FF;
margin:28px 0;
">
<p style="color:#5F78B5;font-size:17px;">
⚠ Risk Analysis &nbsp; | &nbsp;
📈 ROI Calculator &nbsp; | &nbsp;
💰 Position Size &nbsp; | &nbsp;
💥 Liquidation
</p>

</div>

</div>
""", unsafe_allow_html=True)
       render_tips()
       return
    st.markdown("---")
    result = calculate_trade(trade_input)
    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("Home"):
            st.rerun()
    render_results(trade_input, result)

if __name__ == "__main__":
    main()
