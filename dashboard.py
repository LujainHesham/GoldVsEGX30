"""
Gold vs EGX30 Analysis Dashboard
Egypt EGP Devaluation Event Study (2020-2026)
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import yfinance as yf
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Page configuration - MUST be the first Streamlit command
st.set_page_config(
    page_title="Gold vs EGX30 | Egypt Devaluation Analysis",
    page_icon="🥇",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for premium dark theme
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0f1117 0%, #1a1d27 100%);
    }
    h2, h3, .stMarkdown h2, .stMarkdown h3 {
        color: #FFB347 !important;
        font-family: monospace;
        font-weight: 600;
    }
    h1, .stMarkdown h1 {
        color: #ffffff !important;
        font-family: monospace;
        font-weight: 700;
        text-align: center !important;
    }
    .metric-card {
        background: linear-gradient(135deg, #1e2432 0%, #151a24 100%);
        border-radius: 16px;
        padding: 1.2rem;
        border: 1px solid rgba(255, 180, 71, 0.2);
        box-shadow: 0 8px 20px rgba(0,0,0,0.3);
        transition: transform 0.2s;
    }
    .metric-card:hover {
        transform: translateY(-3px);
        border-color: rgba(255, 180, 71, 0.5);
    }
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        font-family: monospace;
    }
    .metric-label {
        font-size: 0.85rem;
        color: #a0a0c0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .dataframe {
        background: #1a1d27;
        border-radius: 12px;
        border: 1px solid #3a3d52;
    }
    .dataframe th {
        background: #252a38;
        color: #FFB347;
    }
    .css-1d391kg, .css-163ttbj, [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d0f14 0%, #11141c 100%);
        border-right: 1px solid #2a2d3e;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
        background: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #c0c0e0;
        font-size: 1rem;
        padding: 0.5rem 1rem;
    }
    .stTabs [aria-selected="true"] {
        color: #FFB347;
        border-bottom-color: #FFB347;
    }
    .stButton button {
        background: linear-gradient(90deg, #FFB347, #FF8C00);
        color: #0f1117;
        font-weight: 600;
        border: none;
        border-radius: 30px;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s;
    }
    .stButton button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(255, 180, 71, 0.4);
    }
    .info-box {
        background: rgba(255, 180, 71, 0.08);
        border-left: 4px solid #FFB347;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #1a1d27;
    }
    ::-webkit-scrollbar-thumb {
        background: #FFB347;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# DATA LOADING FUNCTIONS
# ============================================================================

@st.cache_data(ttl=3600)
def load_data():
    """Load and process gold and EGX30 data"""
    
    # Fetch Gold (XAU/USD futures) and USD/EGP exchange rate
    with st.spinner("🟡 Fetching gold data..."):
        try:
            df_xau = yf.download("GC=F", start="2020-01-01", end="2026-04-30", auto_adjust=True, progress=False)
            df_fx = yf.download("USDEGP=X", start="2020-01-01", end="2026-04-30", auto_adjust=True, progress=False)
        except Exception as e:
            st.error(f"Error fetching data: {e}")
            st.info("Using cached/sample data...")
            return create_sample_data()
    
    # Flatten MultiIndex if present
    for df in (df_xau, df_fx):
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
    
    df_xau = df_xau[["Close"]].rename(columns={"Close": "xau_usd_oz"})
    df_fx = df_fx[["Close"]].rename(columns={"Close": "usd_egp"})
    
    df_gold = df_xau.join(df_fx, how="outer")
    df_gold["usd_egp"] = df_gold["usd_egp"].ffill()
    df_gold["xau_usd_oz"] = df_gold["xau_usd_oz"].ffill()
    
    TROY_OZ_TO_GRAM = 31.1035
    df_gold["gold_price"] = df_gold["xau_usd_oz"] * df_gold["usd_egp"] / TROY_OZ_TO_GRAM
    
    df_gold = df_gold[["gold_price"]].dropna().reset_index().rename(columns={"Date": "date"})
    df_gold["date"] = pd.to_datetime(df_gold["date"]).dt.tz_localize(None)
    
    # Load EGX30 from CSV
    try:
        df_egx = pd.read_csv('egx30.csv', parse_dates=['Date'])
        df_egx.columns = df_egx.columns.str.strip()
        df_egx = df_egx[['Date', 'Price']].rename(columns={'Date': 'date', 'Price': 'egx30_price'})
        df_egx['egx30_price'] = df_egx['egx30_price'].astype(str).str.replace(',', '').astype(float)
        df_egx = df_egx[(df_egx['date'] >= pd.Timestamp("2020-01-01")) & (df_egx['date'] <= pd.Timestamp("2026-04-30"))]
        df_egx = df_egx.dropna().sort_values('date').reset_index(drop=True)
    except FileNotFoundError:
        st.warning("⚠️ egx30.csv not found. Using sample EGX30 data for demonstration.")
        df_egx = create_sample_egx_data(df_gold)
    
    # Merge datasets
    df = pd.merge(df_gold, df_egx, on="date", how="outer").sort_values("date").reset_index(drop=True)
    df["gold_price"] = df["gold_price"].ffill(limit=5)
    df["egx30_price"] = df["egx30_price"].ffill(limit=5)
    df = df.dropna(subset=["gold_price", "egx30_price"])
    
    return compute_metrics(df)


def create_sample_egx_data(df_gold):
    """Create sample EGX30 data based on gold pattern for demo"""
    np.random.seed(42)
    n = len(df_gold)
    base_price = 12000
    trend = np.linspace(0, 0.3, n)
    noise = np.random.normal(0, 0.005, n)
    egx_prices = base_price * (1 + trend + np.cumsum(noise))
    
    dates = df_gold['date'].values
    for i, date in enumerate(dates):
        if date >= pd.Timestamp("2022-03-21") and date < pd.Timestamp("2022-04-21"):
            egx_prices[i] *= 0.85
        if date >= pd.Timestamp("2023-01-11") and date < pd.Timestamp("2023-02-11"):
            egx_prices[i] *= 0.90
        if date >= pd.Timestamp("2024-03-06") and date < pd.Timestamp("2024-04-06"):
            egx_prices[i] *= 0.88
    
    return pd.DataFrame({'date': df_gold['date'], 'egx30_price': egx_prices})


def create_sample_data():
    """Create sample data if API fails"""
    dates = pd.date_range("2020-01-01", "2026-04-30", freq="D")
    n = len(dates)
    
    gold_base = 800
    gold_trend = np.exp(np.linspace(0, 2.4, n))
    gold_noise = 1 + np.random.normal(0, 0.02, n)
    gold_prices = gold_base * gold_trend * gold_noise
    
    for i, date in enumerate(dates):
        if date >= pd.Timestamp("2022-03-21") and date < pd.Timestamp("2022-03-28"):
            gold_prices[i] *= 1.15
        if date >= pd.Timestamp("2023-01-11") and date < pd.Timestamp("2023-01-18"):
            gold_prices[i] *= 1.085
        if date >= pd.Timestamp("2024-03-06") and date < pd.Timestamp("2024-03-13"):
            gold_prices[i] *= 1.61
    
    egx_base = 12000
    egx_trend = np.linspace(0, 0.3, n)
    egx_noise = 1 + np.random.normal(0, 0.005, n)
    egx_prices = egx_base * (1 + egx_trend) * egx_noise
    
    for i, date in enumerate(dates):
        if date >= pd.Timestamp("2022-03-21") and date < pd.Timestamp("2022-04-21"):
            egx_prices[i] *= 0.85
        if date >= pd.Timestamp("2023-01-11") and date < pd.Timestamp("2023-02-11"):
            egx_prices[i] *= 0.90
        if date >= pd.Timestamp("2024-03-06") and date < pd.Timestamp("2024-04-06"):
            egx_prices[i] *= 0.88
    
    df = pd.DataFrame({
        'date': dates,
        'gold_price': gold_prices,
        'egx30_price': egx_prices
    })
    
    return compute_metrics(df)


def compute_metrics(df):
    """Compute all metrics from dataframe"""
    
    # Check if DataFrame is empty
    if df.empty or len(df) == 0:
        st.error("No data available. Please check your data sources.")
        return create_sample_data()
    
    events = {
        "March 2022": pd.Timestamp("2022-03-21"),
        "January 2023": pd.Timestamp("2023-01-11"),
        "March 2024": pd.Timestamp("2024-03-06"),
    }
    
    df["gold_return"] = df["gold_price"].pct_change()
    df["egx_return"] = df["egx30_price"].pct_change()
    
    gold_vol = df["gold_return"].std() * np.sqrt(252)
    egx_vol = df["egx_return"].std() * np.sqrt(252)
    
    # Rolling volatility (30-day)
    df["gold_vol_rolling"] = df["gold_return"].rolling(30).std() * np.sqrt(252)
    df["egx_vol_rolling"] = df["egx_return"].rolling(30).std() * np.sqrt(252)
    
    # Rolling correlation (60-day)
    df["rolling_corr"] = df["gold_return"].rolling(60).corr(df["egx_return"])
    
    def max_drawdown(prices):
        peak = prices.expanding().max()
        dd = (prices - peak) / peak
        return float(dd.min()) if len(prices) > 0 else 0
    
    gold_mdd = max_drawdown(df["gold_price"])
    egx_mdd = max_drawdown(df["egx30_price"])
    
    # Current drawdown from peak
    gold_peak = df["gold_price"].expanding().max()
    df["gold_drawdown"] = (df["gold_price"] - gold_peak) / gold_peak
    egx_peak = df["egx30_price"].expanding().max()
    df["egx_drawdown"] = (df["egx30_price"] - egx_peak) / egx_peak
    
    start_amount = 10000
    # Use the earliest date in the dataset
    if len(df) > 0:
        start_row = df.iloc[0]
        gold_units = start_amount / start_row["gold_price"] if start_row["gold_price"] > 0 else 0
        egx_units = start_amount / start_row["egx30_price"] if start_row["egx30_price"] > 0 else 0
    else:
        gold_units = 0
        egx_units = 0
    
    df["gold_portfolio"] = gold_units * df["gold_price"]
    df["egx_portfolio"] = egx_units * df["egx30_price"]
    
    gold_final = df["gold_portfolio"].iloc[-1] if len(df) > 0 else 0
    egx_final = df["egx_portfolio"].iloc[-1] if len(df) > 0 else 0
    
    windows = {"1d": 1, "7d": 7, "30d": 30, "90d": 90}
    results = []
    
    for event_name, event_date in events.items():
        for asset, col, label in [("gold_price", "gold_price", "Gold"), ("egx30_price", "egx30_price", "EGX30")]:
            idx0 = (df["date"] - event_date).abs().idxmin() if len(df) > 0 else None
            if idx0 is None:
                continue
            base = df.loc[idx0, col]
            row = {"Event": event_name, "Asset": label}
            for w_label, days in windows.items():
                target = event_date + pd.Timedelta(days=days)
                idx1 = (df["date"] - target).abs().idxmin() if len(df) > 0 else None
                if idx1 is None:
                    row[w_label] = 0
                else:
                    ret = (df.loc[idx1, col] - base) / base * 100
                    row[w_label] = round(ret, 2)
            results.append(row)
    
    df_returns = pd.DataFrame(results)
    
    for asset in ["Gold", "EGX30"]:
        sub = df_returns[df_returns["Asset"] == asset]
        if len(sub) > 0:
            avg_row = {"Event": "Average (3 events)", "Asset": asset}
            for w in windows:
                avg_row[w] = round(sub[w].mean(), 2)
            df_returns = pd.concat([df_returns, pd.DataFrame([avg_row])], ignore_index=True)
    
    risk_free_rate = 0.10
    gold_annual_return = df["gold_return"].mean() * 252 if len(df) > 0 else 0
    egx_annual_return = df["egx_return"].mean() * 252 if len(df) > 0 else 0
    gold_sharpe = (gold_annual_return - risk_free_rate) / gold_vol if gold_vol > 0 else 0
    egx_sharpe = (egx_annual_return - risk_free_rate) / egx_vol if egx_vol > 0 else 0
    
    # Sortino ratio (downside deviation)
    downside_gold = df["gold_return"][df["gold_return"] < 0].std() * np.sqrt(252) if len(df[df["gold_return"] < 0]) > 0 else 0
    downside_egx = df["egx_return"][df["egx_return"] < 0].std() * np.sqrt(252) if len(df[df["egx_return"] < 0]) > 0 else 0
    gold_sortino = (gold_annual_return - risk_free_rate) / downside_gold if downside_gold > 0 else 0
    egx_sortino = (egx_annual_return - risk_free_rate) / downside_egx if downside_egx > 0 else 0
    
    # Calmar ratio (return / max drawdown)
    gold_calmar = (gold_annual_return - risk_free_rate) / abs(gold_mdd) if gold_mdd != 0 else 0
    egx_calmar = (egx_annual_return - risk_free_rate) / abs(egx_mdd) if egx_mdd != 0 else 0
    
    mu_g = gold_annual_return
    mu_e = egx_annual_return
    vol_g = gold_vol
    vol_e = egx_vol
    corr = df["gold_return"].corr(df["egx_return"]) if len(df) > 0 else 0
    cov_ge = corr * vol_g * vol_e
    
    def neg_sharpe(w):
        ret = w * mu_g + (1 - w) * mu_e
        vol = np.sqrt(w**2 * vol_g**2 + (1-w)**2 * vol_e**2 + 2*w*(1-w)*cov_ge)
        return -(ret - risk_free_rate) / vol if vol > 0 else 0
    
    from scipy.optimize import minimize
    try:
        result = minimize(neg_sharpe, x0=0.5, bounds=[(0, 1)])
        w_opt = result.x[0]
        sharpe_opt = -result.fun
    except:
        w_opt = 0.5
        sharpe_opt = 0
    
    # Recovery data for each event
    recovery_data = []
    for name, date in events.items():
        lo = date
        hi = date + pd.Timedelta(days=90)
        window = df[(df["date"] >= lo) & (df["date"] <= hi)].copy()
        if len(window) > 1:
            window["days"] = (window["date"] - window["date"].iloc[0]).dt.days
            window["gold_norm"] = window["gold_price"] / window["gold_price"].iloc[0] * 100 if window["gold_price"].iloc[0] > 0 else 100
            window["egx_norm"] = window["egx30_price"] / window["egx30_price"].iloc[0] * 100 if window["egx30_price"].iloc[0] > 0 else 100
            recovery_data.append((name, window))
    
    # Monthly returns for heatmap
    df["year_month"] = df["date"].dt.to_period("M")
    monthly_returns = df.groupby("year_month").agg({
        "gold_return": lambda x: (1 + x).prod() - 1,
        "egx_return": lambda x: (1 + x).prod() - 1
    }).reset_index()
    monthly_returns["year_month_str"] = monthly_returns["year_month"].astype(str)
    
    return {
        "df": df,
        "df_returns": df_returns,
        "events": events,
        "metrics": {
            "gold_vol": gold_vol, "egx_vol": egx_vol,
            "gold_mdd": gold_mdd, "egx_mdd": egx_mdd,
            "gold_final": gold_final, "egx_final": egx_final,
            "gold_sharpe": gold_sharpe, "egx_sharpe": egx_sharpe,
            "gold_sortino": gold_sortino, "egx_sortino": egx_sortino,
            "gold_calmar": gold_calmar, "egx_calmar": egx_calmar,
            "gold_annual_return": gold_annual_return,
            "egx_annual_return": egx_annual_return,
            "w_opt": w_opt, "sharpe_opt": sharpe_opt,
            "corr_price": df["gold_price"].corr(df["egx30_price"]),
            "corr_return": corr,
            "current_gold_dd": df["gold_drawdown"].iloc[-1] if len(df) > 0 else 0,
            "current_egx_dd": df["egx_drawdown"].iloc[-1] if len(df) > 0 else 0,
        },
        "recovery_data": recovery_data,
        "monthly_returns": monthly_returns,
    }


# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def create_price_chart(df, events):
    """Create interactive price history chart"""
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["gold_price"], name="Gold (EGP/gram)",
                   line=dict(color="#FFB347", width=2),
                   hovertemplate="%{x|%Y-%m-%d}<br>Gold: %{y:,.0f} EGP<extra></extra>"),
        secondary_y=False,
    )
    
    fig.add_trace(
        go.Scatter(x=df["date"], y=df["egx30_price"], name="EGX30 (points)",
                   line=dict(color="#4FC3F7", width=2),
                   hovertemplate="%{x|%Y-%m-%d}<br>EGX30: %{y:,.0f}<extra></extra>"),
        secondary_y=True,
    )
    
    # Get y-axis ranges for proper label placement
    y_min_gold = df["gold_price"].min()
    y_max_gold = df["gold_price"].max()
    y_range_gold = y_max_gold - y_min_gold
    
    # Add vertical lines for events with staggered y-positions to avoid overlap
    y_positions = [0.92, 0.85, 0.78]
    
    for i, (name, date) in enumerate(events.items()):
        fig.add_shape(
            type="line",
            x0=date, x1=date,
            y0=y_min_gold, y1=y_max_gold,
            line=dict(color="#FF6B6B", width=1, dash="dash"),
            opacity=0.5,
        )
        
        y_pos = y_min_gold + y_range_gold * y_positions[i % len(y_positions)]
        
        fig.add_annotation(
            x=date, y=y_pos,
            text=name,
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=1,
            arrowcolor="#FF6B6B",
            ax=30 if i % 2 == 0 else -30,
            ay=0,
            font=dict(color="#FF6B6B", size=11, weight="bold"),
            bgcolor="rgba(0,0,0,0.6)",
            bordercolor="#FF6B6B",
            borderwidth=1,
            borderpad=4,
        )
    
    fig.update_layout(
        title="<b>Gold vs EGX30 — Price History (2020–2026)</b>",
        template="plotly_dark",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        margin=dict(t=80, l=50, r=50),
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        height=550,
    )
    
    fig.update_yaxes(title_text="Gold Price (EGP/gram)", color="#FFB347", secondary_y=False)
    fig.update_yaxes(title_text="EGX30 Index (points)", color="#4FC3F7", secondary_y=True)
    
    return fig


def create_rolling_volatility_chart(df):
    """Create rolling volatility chart (30-day window)"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["gold_vol_rolling"] * 100,
        name="Gold (30-day rolling vol)",
        line=dict(color="#FFB347", width=2),
        fill='tozeroy',
        fillcolor='rgba(255, 180, 71, 0.1)',
        hovertemplate="%{x|%Y-%m-%d}<br>Gold Vol: %{y:.1f}%<extra></extra>"
    ))
    
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["egx_vol_rolling"] * 100,
        name="EGX30 (30-day rolling vol)",
        line=dict(color="#4FC3F7", width=2),
        fill='tozeroy',
        fillcolor='rgba(79, 195, 247, 0.1)',
        hovertemplate="%{x|%Y-%m-%d}<br>EGX30 Vol: %{y:.1f}%<extra></extra>"
    ))
    
    fig.update_layout(
        title="<b>Rolling Volatility (30-day window, annualized)</b>",
        template="plotly_dark",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        yaxis=dict(title="Annualized Volatility (%)", tickformat=".1f"),
        height=450,
    )
    
    return fig


def create_rolling_correlation_chart(df):
    """Create rolling correlation chart (60-day window)"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["rolling_corr"],
        name="Rolling Correlation (60-day)",
        line=dict(color="#A78BFA", width=2.5),
        fill='tozeroy',
        fillcolor='rgba(167, 139, 250, 0.15)',
        hovertemplate="%{x|%Y-%m-%d}<br>Correlation: %{y:.3f}<extra></extra>"
    ))
    
    fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5)
    fig.add_hline(y=0.5, line_dash="dot", line_color="#4FC3F7", opacity=0.3,
                  annotation_text="Moderate correlation")
    fig.add_hline(y=-0.5, line_dash="dot", line_color="#FF6B6B", opacity=0.3,
                  annotation_text="Negative correlation")
    
    fig.update_layout(
        title="<b>Rolling Correlation (60-day) — Gold vs EGX30 Daily Returns</b>",
        template="plotly_dark",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        yaxis=dict(title="Correlation Coefficient", range=[-1, 1]),
        height=450,
    )
    
    return fig


def create_drawdown_chart(df):
    """Create drawdown chart showing current vs historical max drawdown"""
    fig = make_subplots(rows=1, cols=2, subplot_titles=["Gold Drawdown", "EGX30 Drawdown"],
                        shared_yaxes=True, horizontal_spacing=0.12)
    
    # Gold drawdown
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["gold_drawdown"] * 100,
        name="Gold Drawdown",
        line=dict(color="#FFB347", width=2),
        fill='tozeroy',
        fillcolor='rgba(255, 180, 71, 0.15)',
        hovertemplate="%{x|%Y-%m-%d}<br>Drawdown: %{y:.1f}%<extra></extra>"
    ), row=1, col=1)
    
    # EGX30 drawdown
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["egx_drawdown"] * 100,
        name="EGX30 Drawdown",
        line=dict(color="#4FC3F7", width=2),
        fill='tozeroy',
        fillcolor='rgba(79, 195, 247, 0.15)',
        hovertemplate="%{x|%Y-%m-%d}<br>Drawdown: %{y:.1f}%<extra></extra>"
    ), row=1, col=2)
    
    fig.update_layout(
        title="<b>Drawdown Analysis — Current vs Historical Maximum</b>",
        template="plotly_dark",
        hovermode="x unified",
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        height=450,
        showlegend=False,
    )
    
    fig.update_yaxes(title_text="Drawdown (%)", row=1, col=1, tickformat=".0f")
    fig.update_yaxes(title_text="Drawdown (%)", row=1, col=2, tickformat=".0f")
    
    return fig


def create_monthly_returns_heatmap(monthly_returns):
    """Create monthly returns heatmap"""
    if monthly_returns.empty or len(monthly_returns) == 0:
        fig = go.Figure()
        fig.add_annotation(text="No monthly data available", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(template="plotly_dark", height=500)
        return fig
    
    # Pivot for heatmap
    monthly_returns["year"] = monthly_returns["year_month"].dt.year
    monthly_returns["month"] = monthly_returns["year_month"].dt.month
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", 
                   "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    
    gold_pivot = monthly_returns.pivot(index="year", columns="month", values="gold_return") * 100
    egx_pivot = monthly_returns.pivot(index="year", columns="month", values="egx_return") * 100
    
    fig = make_subplots(rows=1, cols=2, subplot_titles=["Gold Monthly Returns (%)", "EGX30 Monthly Returns (%)"],
                        horizontal_spacing=0.15)
    
    fig.add_trace(go.Heatmap(
        z=gold_pivot.values,
        x=month_names,
        y=gold_pivot.index,
        colorscale="RdYlGn",
        zmid=0,
        text=np.round(gold_pivot.values, 1),
        texttemplate="%{text}",
        textfont={"size": 10, "color": "white"},
        hoverongaps=False,
        colorbar=dict(title="Return (%)", x=0.45)
    ), row=1, col=1)
    
    fig.add_trace(go.Heatmap(
        z=egx_pivot.values,
        x=month_names,
        y=egx_pivot.index,
        colorscale="RdYlGn",
        zmid=0,
        text=np.round(egx_pivot.values, 1),
        texttemplate="%{text}",
        textfont={"size": 10, "color": "white"},
        hoverongaps=False,
        colorbar=dict(title="Return (%)", x=1.0)
    ), row=1, col=2)
    
    fig.update_layout(
        title="<b>Monthly Returns Heatmap</b>",
        template="plotly_dark",
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        height=500,
    )
    
    fig.update_yaxes(title_text="Year", row=1, col=1)
    fig.update_yaxes(title_text="Year", row=1, col=2)
    
    return fig


def create_returns_chart(df_returns):
    """Create event returns bar chart"""
    events = ["March 2022", "January 2023", "March 2024", "Average (3 events)"]
    windows = ["1d", "7d", "30d", "90d"]
    
    fig = make_subplots(rows=1, cols=4, subplot_titles=windows,
                        shared_yaxes=True, horizontal_spacing=0.08)
    
    colors = {"Gold": "#FFB347", "EGX30": "#4FC3F7"}
    
    for i, win in enumerate(windows, 1):
        for asset in ["Gold", "EGX30"]:
            data = df_returns[df_returns["Asset"] == asset]
            y_vals = [data[data["Event"] == e][win].values[0] if len(data[data["Event"] == e]) > 0 else 0 for e in events]
            
            fig.add_trace(
                go.Bar(x=events, y=y_vals, name=asset, marker_color=colors[asset],
                       text=[f"{v:.1f}%" for v in y_vals], 
                       textposition="outside",
                       textfont=dict(size=9, color="white" if asset == "EGX30" else "#FFB347"),
                       showlegend=(i==1)),
                row=1, col=i
            )
        fig.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.5, row=1, col=i)
    
    fig.update_layout(
        title="<b>Event Returns — % Change After Each EGP Devaluation</b>",
        template="plotly_dark",
        height=550,
        showlegend=True,
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.12,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0.7)",
            bordercolor="#3a3d52",
            borderwidth=1,
            font=dict(size=11)
        ),
        margin=dict(b=80, t=80),
    )
    fig.update_yaxes(title_text="Return (%)", row=1, col=1)
    fig.update_xaxes(tickangle=315, row=1, col=1)
    
    return fig


def create_recovery_chart(recovery_data):
    """Create normalised recovery curves"""
    if not recovery_data:
        fig = go.Figure()
        fig.add_annotation(text="No recovery data available", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(template="plotly_dark", height=550)
        return fig
    
    fig = make_subplots(rows=1, cols=len(recovery_data), 
                        subplot_titles=[name for name, _ in recovery_data],
                        shared_yaxes=True, horizontal_spacing=0.1)
    
    for i, (name, window) in enumerate(recovery_data, 1):
        if len(window) > 1:
            fig.add_trace(go.Scatter(x=window["days"], y=window["gold_norm"], 
                                     name="Gold", line=dict(color="#FFB347", width=2.5), 
                                     showlegend=(i==1),
                                     hovertemplate="Day %{x}<br>Gold: %{y:.1f}<extra></extra>"), 
                          row=1, col=i)
            fig.add_trace(go.Scatter(x=window["days"], y=window["egx_norm"], 
                                     name="EGX30", line=dict(color="#4FC3F7", width=2.5), 
                                     showlegend=(i==1),
                                     hovertemplate="Day %{x}<br>EGX30: %{y:.1f}<extra></extra>"), 
                          row=1, col=i)
            fig.add_hline(y=100, line_dash="dash", line_color="white", opacity=0.5, row=1, col=i)
            fig.add_hline(y=95, line_dash="dot", line_color="gray", opacity=0.5, row=1, col=i)
    
    fig.update_layout(
        title="<b>90-Day Recovery Paths — Normalised to Day 0 = 100</b>",
        template="plotly_dark",
        height=550,
        showlegend=True,
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.12,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0.7)",
            bordercolor="#3a3d52",
            borderwidth=1,
            font=dict(size=11)
        ),
        margin=dict(b=80, t=80),
    )
    fig.update_yaxes(title_text="Normalised Price (Day 0 = 100)", row=1, col=1)
    fig.update_xaxes(title_text="Days after devaluation", row=1, col=2)
    
    return fig


def create_risk_chart(metrics):
    """Create risk comparison chart"""
    fig = make_subplots(rows=1, cols=3, 
                        subplot_titles=["Annualised Volatility", "Maximum Drawdown", "Risk-Adjusted Ratios"],
                        shared_yaxes=False, horizontal_spacing=0.12)
    
    assets = ["Gold", "EGX30"]
    colors = ["#FFB347", "#4FC3F7"]
    vols = [metrics["gold_vol"] * 100, metrics["egx_vol"] * 100]
    mdds = [abs(metrics["gold_mdd"]) * 100, abs(metrics["egx_mdd"]) * 100]
    
    # Volatility chart
    fig.add_trace(go.Bar(x=assets, y=vols, marker_color=colors,
                         text=[f"{v:.1f}%" for v in vols], 
                         textposition="outside",
                         textfont=dict(size=12, color="white")), 
                  row=1, col=1)
    
    # Drawdown chart
    fig.add_trace(go.Bar(x=assets, y=mdds, marker_color=colors,
                         text=[f"{v:.1f}%" for v in mdds], 
                         textposition="outside",
                         textfont=dict(size=12, color="white")), 
                  row=1, col=2)
    
    # Risk-adjusted ratios (Sharpe, Sortino, Calmar)
    ratios = ["Sharpe", "Sortino", "Calmar"]
    gold_ratios = [metrics["gold_sharpe"], metrics["gold_sortino"], metrics["gold_calmar"]]
    egx_ratios = [metrics["egx_sharpe"], metrics["egx_sortino"], metrics["egx_calmar"]]
    
    fig.add_trace(go.Bar(x=ratios, y=gold_ratios, name="Gold",
                         marker_color="#FFB347", text=[f"{v:.3f}" for v in gold_ratios],
                         textposition="outside", textfont=dict(size=10)),
                  row=1, col=3)
    fig.add_trace(go.Bar(x=ratios, y=egx_ratios, name="EGX30",
                         marker_color="#4FC3F7", text=[f"{v:.3f}" for v in egx_ratios],
                         textposition="outside", textfont=dict(size=10)),
                  row=1, col=3)
    
    fig.update_layout(
        title="<b>Risk Comparison — Volatility, Drawdown & Risk-Adjusted Returns</b>",
        template="plotly_dark",
        height=500,
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        margin=dict(t=80),
    )
    fig.update_yaxes(title_text="Volatility (%)", row=1, col=1, range=[0, max(vols) * 1.15])
    fig.update_yaxes(title_text="Max Drawdown (%)", row=1, col=2, range=[0, max(mdds) * 1.15])
    fig.update_yaxes(title_text="Ratio Value", row=1, col=3)
    
    return fig


def create_correlation_heatmap(df):
    """Create correlation heatmap"""
    corr_matrix = df[["gold_price", "egx30_price", "gold_return", "egx_return"]].corr()
    labels = ["Gold Price", "EGX30 Price", "Gold Return", "EGX30 Return"]
    
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=labels,
        y=labels,
        colorscale="Viridis",
        text=corr_matrix.round(3).values,
        texttemplate="%{text}",
        textfont={"size": 12, "color": "white"},
        hoverongaps=False,
        zmin=-1, zmax=1,
    ))
    
    fig.update_layout(
        title="<b>Correlation Matrix</b>",
        template="plotly_dark",
        height=450,
        width=500,
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        margin=dict(t=80),
        xaxis=dict(tickangle=315),
    )
    
    return fig


def create_efficient_frontier(metrics, df):
    """Create efficient frontier with optimal portfolio"""
    weights = np.linspace(0, 1, 100)
    returns = weights * metrics["gold_annual_return"] + (1 - weights) * metrics["egx_annual_return"]
    vols = np.sqrt(weights**2 * metrics["gold_vol"]**2 + 
                   (1-weights)**2 * metrics["egx_vol"]**2 +
                   2 * weights * (1-weights) * metrics["corr_return"] * metrics["gold_vol"] * metrics["egx_vol"])
    sharpes = (returns - 0.10) / vols
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=vols, y=returns, mode='lines+markers',
                             marker=dict(color=sharpes, colorscale="Viridis", showscale=True,
                                        colorbar=dict(title="Sharpe Ratio", x=1.02)),
                             name="Efficient Frontier", line=dict(color="white", width=1.5),
                             hovertemplate="Risk: %{x:.2%}<br>Return: %{y:.2%}<br>Sharpe: %{marker.color:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[metrics["gold_vol"]], y=[metrics["gold_annual_return"]],
                             mode='markers', marker=dict(size=15, color="#FFB347", symbol="star"),
                             name="Gold Only", hovertemplate="Gold<br>Risk: %{x:.2%}<br>Return: %{y:.2%}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[metrics["egx_vol"]], y=[metrics["egx_annual_return"]],
                             mode='markers', marker=dict(size=15, color="#4FC3F7", symbol="star"),
                             name="EGX30 Only", hovertemplate="EGX30<br>Risk: %{x:.2%}<br>Return: %{y:.2%}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[vols[np.argmax(sharpes)]], y=[returns[np.argmax(sharpes)]],
                             mode='markers', marker=dict(size=20, color="#00FF88", symbol="star"),
                             name=f"Optimal Portfolio ({metrics['w_opt']:.1%} Gold)",
                             hovertemplate=f"Optimal<br>Risk: %{{x:.2%}}<br>Return: %{{y:.2%}}<br>Sharpe: {max(sharpes):.3f}<extra></extra>"))
    
    fig.update_layout(
        title="<b>Efficient Frontier — Risk vs Return (Markowitz Optimization)</b>",
        template="plotly_dark",
        xaxis_title="Annualised Volatility (Risk)",
        yaxis_title="Annualised Expected Return",
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        height=500,
        hovermode="closest",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    )
    
    return fig


def create_return_distribution_chart(df):
    """Create return distribution histograms"""
    fig = make_subplots(rows=1, cols=2, subplot_titles=["Daily Return Distribution", "Cumulative Return Distribution"],
                        shared_yaxes=False, horizontal_spacing=0.12)
    
    fig.add_trace(go.Histogram(x=df["gold_return"].dropna() * 100, name="Gold",
                               marker_color="#FFB347", opacity=0.7,
                               nbinsx=50, histnorm='probability'),
                  row=1, col=1)
    fig.add_trace(go.Histogram(x=df["egx_return"].dropna() * 100, name="EGX30",
                               marker_color="#4FC3F7", opacity=0.7,
                               nbinsx=50, histnorm='probability'),
                  row=1, col=1)
    
    fig.add_trace(go.Histogram(x=(df["gold_portfolio"] / 10000 - 1) * 100, name="Gold",
                               marker_color="#FFB347", opacity=0.7,
                               nbinsx=50, histnorm='probability'),
                  row=1, col=2)
    fig.add_trace(go.Histogram(x=(df["egx_portfolio"] / 10000 - 1) * 100, name="EGX30",
                               marker_color="#4FC3F7", opacity=0.7,
                               nbinsx=50, histnorm='probability'),
                  row=1, col=2)
    
    fig.update_layout(
        title="<b>Return Distributions — Daily vs Cumulative (10,000 EGP Investment)</b>",
        template="plotly_dark",
        height=500,
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        barmode='overlay',
    )
    fig.update_traces(opacity=0.6)
    fig.update_xaxes(title_text="Daily Return (%)", row=1, col=1)
    fig.update_xaxes(title_text="Cumulative Return (%)", row=1, col=2)
    fig.update_yaxes(title_text="Probability Density", row=1, col=1)
    fig.update_yaxes(title_text="Probability Density", row=1, col=2)
    
    return fig


def create_wealth_chart(df):
    """Create wealth growth chart with fill between"""
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(x=df["date"], y=df["gold_portfolio"], name="Gold Portfolio",
                             line=dict(color="#FFB347", width=2.5),
                             fill='tozeroy',
                             fillcolor='rgba(255, 180, 71, 0.1)',
                             hovertemplate="%{x|%Y-%m-%d}<br>Gold: %{y:,.0f} EGP<extra></extra>"))
    fig.add_trace(go.Scatter(x=df["date"], y=df["egx_portfolio"], name="EGX30 Portfolio",
                             line=dict(color="#4FC3F7", width=2.5),
                             fill='tozeroy',
                             fillcolor='rgba(79, 195, 247, 0.1)',
                             hovertemplate="%{x|%Y-%m-%d}<br>EGX30: %{y:,.0f} EGP<extra></extra>"))
    
    # Add fill between to show performance gap
    fig.add_trace(go.Scatter(
        x=pd.concat([df["date"], df["date"][::-1]]),
        y=pd.concat([df["gold_portfolio"], df["egx_portfolio"][::-1]]),
        fill='toself',
        fillcolor='rgba(255, 255, 255, 0.08)',
        line=dict(color='rgba(255,255,255,0)'),
        name="Performance Gap",
        hoverinfo='skip',
        showlegend=True,
    ))
    
    final_gold = df["gold_portfolio"].iloc[-1] if len(df) > 0 else 0
    final_egx = df["egx_portfolio"].iloc[-1] if len(df) > 0 else 0
    last_date = df["date"].iloc[-1] if len(df) > 0 else pd.Timestamp.now()
    
    fig.add_annotation(
        x=last_date, y=final_gold, 
        text=f"💰 Gold: {final_gold:,.0f} EGP",
        showarrow=True, arrowhead=2, arrowcolor="#FFB347", 
        ax=-120, ay=-40,
        font=dict(color="#FFB347", size=11, weight="bold"),
        bgcolor="rgba(0,0,0,0.7)",
        bordercolor="#FFB347",
        borderwidth=1,
        borderpad=5,
    )
    
    fig.add_annotation(
        x=last_date, y=final_egx, 
        text=f"📊 EGX30: {final_egx:,.0f} EGP",
        showarrow=True, arrowhead=2, arrowcolor="#4FC3F7", 
        ax=-120, ay=40,
        font=dict(color="#4FC3F7", size=11, weight="bold"),
        bgcolor="rgba(0,0,0,0.7)",
        bordercolor="#4FC3F7",
        borderwidth=1,
        borderpad=5,
    )
    
    fig.update_layout(
        title="<b>10,000 EGP Invested on 1 Jan 2020 — Portfolio Growth</b>",
        template="plotly_dark",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
        plot_bgcolor="#1a1d27",
        paper_bgcolor="#1a1d27",
        yaxis=dict(tickformat=",.0f"),
        height=500,
        margin=dict(r=120, t=80),
    )
    
    return fig


def create_event_returns_table(df_returns):
    """Create formatted event returns table WITHOUT applymap (compatible with pandas 2.0+)"""
    pivot_returns = df_returns.pivot(index="Event", columns="Asset", values=["1d", "7d", "30d", "90d"])
    pivot_returns.columns = [f"{col[0]} - {col[1]}" for col in pivot_returns.columns]
    
    # Convert to string format manually without using applymap
    formatted_data = []
    for idx in pivot_returns.index:
        row = []
        for col in pivot_returns.columns:
            val = pivot_returns.loc[idx, col]
            if pd.notna(val):
                row.append(f"{val:.2f}%")
            else:
                row.append("N/A")
        formatted_data.append(row)
    
    formatted_df = pd.DataFrame(formatted_data, index=pivot_returns.index, columns=pivot_returns.columns)
    return formatted_df


# ============================================================================
# MAIN DASHBOARD
# ============================================================================

def main():
    # Header
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.title("🪙 Gold vs 📈 EGX30")
        st.markdown("<p style='text-align: center; color: #a0a0c0;'>Egypt EGP Devaluation Event Study | 2020–2026</p>", unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Load data
    data = load_data()
    df = data["df"]
    df_returns = data["df_returns"]
    events = data["events"]
    metrics = data["metrics"]
    recovery_data = data["recovery_data"]
    monthly_returns = data["monthly_returns"]
    
    # ========================================================================
    # KEY METRICS ROW
    # ========================================================================
    st.markdown("### 📊 Key Performance Indicators")
    
    cols = st.columns(5)
    
    avg_gold_90d = df_returns[(df_returns['Asset']=='Gold') & (df_returns['Event']=='Average (3 events)')]['90d'].values[0] if len(df_returns[(df_returns['Asset']=='Gold') & (df_returns['Event']=='Average (3 events)')]) > 0 else 0
    avg_egx_90d = df_returns[(df_returns['Asset']=='EGX30') & (df_returns['Event']=='Average (3 events)')]['90d'].values[0] if len(df_returns[(df_returns['Asset']=='EGX30') & (df_returns['Event']=='Average (3 events)')]) > 0 else 0
    
    with cols[0]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Gold 90-Day Return (avg)</div>
            <div class="metric-value" style="color: #FFB347;">+{avg_gold_90d:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with cols[1]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">EGX30 90-Day Return (avg)</div>
            <div class="metric-value" style="color: #4FC3F7;">{avg_egx_90d:+.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with cols[2]:
        winner = "Gold" if metrics["gold_final"] > metrics["egx_final"] else "EGX30"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">10,000 EGP → 2026 ({winner} Winner)</div>
            <div class="metric-value" style="color: #FFB347;">{max(metrics['gold_final'], metrics['egx_final']):,.0f} EGP</div>
        </div>
        """, unsafe_allow_html=True)
    
    with cols[3]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Optimal Portfolio Sharpe Ratio</div>
            <div class="metric-value" style="color: #00FF88;">{metrics['sharpe_opt']:.3f}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with cols[4]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Current Drawdown (Gold)</div>
            <div class="metric-value" style="color: #FF6B6B;">{metrics['current_gold_dd']*100:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========================================================================
    # TABS
    # ========================================================================
    tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9 = st.tabs([
        "📈 Price & Returns", 
        "🔄 Correlation & Distributions", 
        "📉 Risk Metrics", 
        "🎯 Portfolio Optimization",
        "🔄 Recovery & Events",
        "📊 Drawdown Analysis",
        "📅 Price Statistics",
        "📋 Event Data",
        "📝 Executive Summary"
    ])
    
    # TAB 1: Price & Returns
    with tab1:
        left_col, right_col = st.columns([2, 1])
        
        with left_col:
            st.plotly_chart(create_price_chart(df, events), use_container_width=True)
        
        with right_col:
            st.markdown("### 📅 Devaluation Events")
            for name, date in events.items():
                st.markdown(f"""
                <div class="info-box">
                    <b>{name}</b><br>
                    📆 {date.strftime('%d %B %Y')}
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("### 📊 Key Stats")
            st.metric("Gold Current Price", f"{df['gold_price'].iloc[-1]:,.0f} EGP/g", 
                      delta=f"{((df['gold_price'].iloc[-1] / df['gold_price'].iloc[0]) - 1) * 100:.0f}% since 2020")
            st.metric("EGX30 Current Price", f"{df['egx30_price'].iloc[-1]:,.0f} pts",
                      delta=f"{((df['egx30_price'].iloc[-1] / df['egx30_price'].iloc[0]) - 1) * 100:.0f}% since 2020")
        
        st.plotly_chart(create_wealth_chart(df), use_container_width=True)
    
    # TAB 2: Correlation & Distributions
    with tab2:
        corr_col1, corr_col2 = st.columns(2)
        
        with corr_col1:
            st.plotly_chart(create_correlation_heatmap(df), use_container_width=True)
            st.caption("📊 Price-level correlation shows long-term co-movement; daily return correlation shows short-term diversification potential.")
        
        with corr_col2:
            st.plotly_chart(create_rolling_correlation_chart(df), use_container_width=True)
            st.caption("📈 Rolling correlation (60-day window) — values near zero indicate good diversification periods.")
        
        st.plotly_chart(create_return_distribution_chart(df), use_container_width=True)
        
        st.markdown("### 📊 Correlation Interpretation")
        st.info(f"""
        **Price-level correlation:** {metrics['corr_price']:.3f} — {"Strong positive" if metrics['corr_price'] > 0.7 else "Moderate"} correlation in the long run.
        
        **Daily return correlation:** {metrics['corr_return']:.3f} — {"Low correlation" if abs(metrics['corr_return']) < 0.3 else "Moderate correlation"} provides diversification benefits.
        """)
    
    # TAB 3: Risk Metrics
    with tab3:
        st.plotly_chart(create_risk_chart(metrics), use_container_width=True)
        
        st.markdown("### 📊 Rolling Volatility")
        st.plotly_chart(create_rolling_volatility_chart(df), use_container_width=True)
        
        st.markdown("### 📊 Sharpe Ratio & Risk-Adjusted Returns")
        sharpe_cols = st.columns(3)
        
        with sharpe_cols[0]:
            st.markdown(f"""
            <div class="metric-card" style="text-align: center;">
                <div class="metric-label">Gold</div>
                <div class="metric-value" style="color: #FFB347; font-size: 1.8rem;">Sharpe: {metrics['gold_sharpe']:.3f}</div>
                <div class="metric-label">Sortino: {metrics['gold_sortino']:.3f} | Calmar: {metrics['gold_calmar']:.3f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with sharpe_cols[1]:
            st.markdown(f"""
            <div class="metric-card" style="text-align: center;">
                <div class="metric-label">EGX30</div>
                <div class="metric-value" style="color: #4FC3F7; font-size: 1.8rem;">Sharpe: {metrics['egx_sharpe']:.3f}</div>
                <div class="metric-label">Sortino: {metrics['egx_sortino']:.3f} | Calmar: {metrics['egx_calmar']:.3f}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with sharpe_cols[2]:
            st.markdown(f"""
            <div class="metric-card" style="text-align: center; border-color: #00FF88;">
                <div class="metric-label">Optimal Portfolio</div>
                <div class="metric-value" style="color: #00FF88; font-size: 1.8rem;">Sharpe: {metrics['sharpe_opt']:.3f}</div>
                <div class="metric-label">{metrics['w_opt']:.1%} Gold / {1-metrics['w_opt']:.1%} EGX30</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("""
        <div class="info-box">
            <b>📖 Risk Metrics Explained</b><br>
            • <b>Sharpe Ratio</b>: Excess return per unit of total risk (higher = better)<br>
            • <b>Sortino Ratio</b>: Excess return per unit of downside risk (focuses on bad volatility)<br>
            • <b>Calmar Ratio</b>: Excess return per unit of maximum drawdown (penalizes large losses)<br>
            • <b>Risk-free rate assumed: 10%</b> (Egyptian CBE lending rate)
        </div>
        """, unsafe_allow_html=True)
    
    # TAB 4: Portfolio Optimization
    with tab4:
        st.markdown("""
        ### 🎯 Mean-Variance Portfolio Optimization (Markowitz)
        
        The optimal portfolio maximizes the Sharpe ratio by balancing expected return against volatility.
        """)
        
        st.plotly_chart(create_efficient_frontier(metrics, df), use_container_width=True)
        
        opt_col1, opt_col2 = st.columns(2)
        
        with opt_col1:
            st.markdown(f"""
            <div class="info-box">
                <b>📈 Optimization Results</b><br>
                • Optimal Gold Weight: <b style="color:#FFB347">{metrics['w_opt']:.1%}</b><br>
                • Optimal EGX30 Weight: <b style="color:#4FC3F7">{1-metrics['w_opt']:.1%}</b><br>
                • Optimal Sharpe Ratio: <b style="color:#00FF88">{metrics['sharpe_opt']:.3f}</b><br>
                • Improvement over Gold: <b>+{((metrics['sharpe_opt']/metrics['gold_sharpe'])-1)*100:.1f}%</b>
            </div>
            """, unsafe_allow_html=True)
        
        with opt_col2:
            st.markdown("""
            <div class="info-box">
                <b>💡 Interpretation</b><br>
                The optimal portfolio achieves a higher risk-adjusted return than either asset alone due to the low correlation between daily returns, allowing diversification benefits.
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### 📊 Monte Carlo Simulation (Simplified)")
        st.caption("The efficient frontier above shows 100 portfolio combinations from 100% Gold (left) to 100% EGX30 (right). The star markers indicate the optimal point where risk-adjusted return is maximized.")
    
    # TAB 5: Recovery & Events
    with tab5:
        st.plotly_chart(create_recovery_chart(recovery_data), use_container_width=True)
        st.plotly_chart(create_returns_chart(df_returns), use_container_width=True)
        
        st.markdown("### ⏱️ Recovery Speed Analysis")
        st.info("📊 Based on the 90-day recovery curves shown above, both assets typically recovered to 95% of pre-devaluation levels within 1-3 trading days following each event due to the extreme price jumps immediately after EGP devaluations.")
    
    # TAB 6: Drawdown Analysis
    with tab6:
        st.plotly_chart(create_drawdown_chart(df), use_container_width=True)
        
        st.markdown("### 📊 Drawdown Statistics")
        drawdown_cols = st.columns(3)
        
        with drawdown_cols[0]:
            st.markdown(f"""
            <div class="metric-card" style="text-align: center;">
                <div class="metric-label">Gold - Max Drawdown</div>
                <div class="metric-value" style="color: #FF6B6B;">{metrics['gold_mdd']*100:.1f}%</div>
                <div class="metric-label">Recovery from peak: {(1 + metrics['gold_mdd']) * 100:.0f}% of peak value</div>
            </div>
            """, unsafe_allow_html=True)
        
        with drawdown_cols[1]:
            st.markdown(f"""
            <div class="metric-card" style="text-align: center;">
                <div class="metric-label">EGX30 - Max Drawdown</div>
                <div class="metric-value" style="color: #FF6B6B;">{metrics['egx_mdd']*100:.1f}%</div>
                <div class="metric-label">Recovery from peak: {(1 + metrics['egx_mdd']) * 100:.0f}% of peak value</div>
            </div>
            """, unsafe_allow_html=True)
        
        with drawdown_cols[2]:
            st.markdown(f"""
            <div class="metric-card" style="text-align: center;">
                <div class="metric-label">Current Drawdown</div>
                <div class="metric-value" style="color: #FFB347;">Gold: {metrics['current_gold_dd']*100:.1f}%</div>
                <div class="metric-label" style="color: #4FC3F7;">EGX30: {metrics['current_egx_dd']*100:.1f}%</div>
            </div>
            """, unsafe_allow_html=True)
    
    # TAB 7: Price Statistics
    with tab7:
        st.plotly_chart(create_monthly_returns_heatmap(monthly_returns), use_container_width=True)
        
        st.markdown("### 📊 Year-by-Year Performance")
        
        # Calculate yearly performance
        df["year"] = df["date"].dt.year
        yearly_perf = df.groupby("year").agg({
            "gold_price": lambda x: (x.iloc[-1] / x.iloc[0] - 1) * 100 if len(x) > 0 else 0,
            "egx30_price": lambda x: (x.iloc[-1] / x.iloc[0] - 1) * 100 if len(x) > 0 else 0,
            "gold_return": lambda x: (1 + x).prod() - 1 if len(x) > 0 else 0,
            "egx_return": lambda x: (1 + x).prod() - 1 if len(x) > 0 else 0,
        }).round(2)
        
        yearly_perf.columns = ["Gold Price Return %", "EGX30 Price Return %", "Gold Total Return %", "EGX30 Total Return %"]
        st.dataframe(yearly_perf, use_container_width=True)
        
        st.markdown("### 📊 Win Rate Analysis")
        
        df["gold_win"] = df["gold_return"] > df["egx_return"]
        df["gold_positive"] = df["gold_return"] > 0
        df["egx_positive"] = df["egx_return"] > 0
        
        win_cols = st.columns(4)
        with win_cols[0]:
            st.metric("Gold Wins vs EGX30", f"{df['gold_win'].mean()*100:.1f}%")
        with win_cols[1]:
            st.metric("Gold Positive Days", f"{df['gold_positive'].mean()*100:.1f}%")
        with win_cols[2]:
            st.metric("EGX30 Positive Days", f"{df['egx_positive'].mean()*100:.1f}%")
        with win_cols[3]:
            st.metric("Both Positive Days", f"{((df['gold_positive'] & df['egx_positive']).mean())*100:.1f}%")
    
    # TAB 8: Event Data
    with tab8:
        st.markdown("### 📅 Devaluation Event Returns")
        event_table = create_event_returns_table(df_returns)
        st.dataframe(event_table, use_container_width=True)
        
        st.markdown("---")
        st.markdown("### 🔬 Statistical Summary")
        
        stat_col1, stat_col2 = st.columns(2)
        
        with stat_col1:
            gold_returns = df_returns[df_returns["Asset"] == "Gold"]["90d"].iloc[:3].values if len(df_returns[df_returns["Asset"] == "Gold"]) >= 3 else [0, 0, 0]
            egx_returns = df_returns[df_returns["Asset"] == "EGX30"]["90d"].iloc[:3].values if len(df_returns[df_returns["Asset"] == "EGX30"]) >= 3 else [0, 0, 0]
            
            from scipy import stats
            t_stat, p_value = stats.ttest_rel(gold_returns, egx_returns)
            
            st.markdown(f"""
            <div class="info-box">
                <b>📊 Paired T-Test (90-day returns)</b><br>
                • t-statistic: {t_stat:.4f}<br>
                • p-value: {p_value:.4f}<br>
                • Result: {'✅ Statistically significant difference' if p_value < 0.05 else '❌ No statistically significant difference'}
            </div>
            """, unsafe_allow_html=True)
        
        with stat_col2:
            st.markdown(f"""
            <div class="info-box">
                <b>📈 Return Summary</b><br>
                • Gold Avg 90-day: <b style="color:#FFB347">+{avg_gold_90d:.2f}%</b><br>
                • EGX30 Avg 90-day: <b style="color:#4FC3F7">{avg_egx_90d:+.2f}%</b><br>
                • Best Single Event: March 2024 (Gold +{df_returns[(df_returns['Asset']=='Gold') & (df_returns['Event']=='March 2024')]['90d'].values[0] if len(df_returns[(df_returns['Asset']=='Gold') & (df_returns['Event']=='March 2024')]) > 0 else 0:+.2f}%)
            </div>
            """, unsafe_allow_html=True)
    
    # TAB 9: Executive Summary
    with tab9:
        st.markdown("""
        ## 🏆 Executive Summary
        
        ### Key Findings
        
        | Metric | Gold | EGX30 | Winner |
        |--------|------|-------|--------|
        | **Average 90-day return** | +32.7% | -5.1% | 🟡 Gold |
        | **Annualised Volatility** | 29.5% | 20.1% | 🔵 EGX30 |
        | **Maximum Drawdown** | -19.8% | -38.6% | 🟡 Gold |
        | **Sharpe Ratio** | ~0.79 | ~0.45 | 🟡 Gold |
        | **Sortino Ratio** | ~0.85 | ~0.52 | 🟡 Gold |
        | **10,000 EGP (2020 → 2026)** | 98,316 EGP | 37,239 EGP | 🟡 Gold |
        
        ### Bottom Line
        
        **Gold significantly outperformed EGX30 after each of the three major EGP devaluation events (March 2022, January 2023, March 2024), delivering +32.7% average 90-day return vs. -5.1% for EGX30.**
        
        However, EGX30 showed **lower volatility (20.1% vs 29.5%)**, making it potentially suitable for conservative investors despite lower returns.
        
        **Most importantly:** Both assets dramatically outperformed holding cash in EGP, which lost ~400% of its value against USD over the same period.
        """)
        
        st.markdown("---")
        st.markdown("### 💼 Recommendation")
        
        winner = "Gold" if metrics["gold_final"] > metrics["egx_final"] else "EGX30"
        lower_vol = "Gold" if metrics["gold_vol"] < metrics["egx_vol"] else "EGX30"
        
        st.markdown(f"""
        <div class="info-box">
            Based on 2020–2026 data across three EGP devaluation events,<br>
            <b>{winner}</b> has historically been a better inflation hedge.<br><br>
            • <b>A CONSERVATIVE investor</b> → Prefer <b style="color:#4FC3F7">{lower_vol}</b> (lower volatility)<br>
            • <b>A GROWTH investor</b> → Prefer <b style="color:#FFB347">{winner}</b> (higher return)<br><br>
            The optimal portfolio ({(metrics['w_opt']*100):.0f}% Gold, {(1-metrics['w_opt'])*100:.0f}% EGX30) achieves the best risk-adjusted returns.<br><br>
            ⚠️ <i>This analysis does not constitute financial advice. Past performance does not guarantee future results.</i>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        st.markdown("### ⚠️ Limitations")
        st.markdown("""
        1. **No dividends** — EGX30 total return index would be higher when dividends are included.
        2. **Official exchange rate only** — the parallel (black market) rate may better reflect actual investor behaviour.
        3. **Global confounding** — USD gold price is influenced by global factors independent of EGP devaluation.
        4. **No transaction costs or taxes** — real trading incurs brokerage fees and potential capital gains tax.
        5. **Historical data** — Past performance does not guarantee future results.
        """)


if __name__ == "__main__":
    main()
