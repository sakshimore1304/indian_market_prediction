####################### PORTFOLIO SIMULATOR UPDATED VERSION#############################

# =====================================================
# Enhanced Live Portfolio Simulator with Risk Governance
# Features: Risk Limits, VaR/CVaR, Regime Detection, Decision Trace, Market Risk Attribution
# =====================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import random
import yfinance as yf
import time
import google.generativeai as genai
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime, timedelta

genai.configure(api_key="AIzaSyDK8PHROWHJCZbCpOgGoo8ks8N9YPGfbW4")

st.set_page_config(page_title="Live Portfolio Simulator", layout="wide", page_icon="🔥")

st.markdown("""
<style>
/* Dark background */
.stApp {
    background-color: #000000;
    color: #F0F0F0;
}

/* --- Animations --- */
@keyframes title-glow {
    0% { text-shadow: 0 0 15px #00bfff, 0 0 30px #00bfff; }
    50% { text-shadow: 0 0 30px #ffd700, 0 0 60px #ffd700; }
    100% { text-shadow: 0 0 15px #00bfff, 0 0 30px #00bfff; }
}
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(15px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes gradientFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
@keyframes border-pulse-glow {
    0% {
      box-shadow: 0 0 5px rgba(0, 255, 255, 0.2), 0 0 10px rgba(0, 255, 255, 0.1);
      border-color: #00ffff;
    }
    50% {
      box-shadow: 0 0 12px rgba(0, 255, 255, 0.4), 0 0 20px rgba(0, 255, 255, 0.2);
      border-color: #99ffff;
    }
    100% {
      box-shadow: 0 0 5px rgba(0, 255, 255, 0.2), 0 0 10px rgba(0, 255, 255, 0.1);
      border-color: #00ffff;
    }
}

/* Main Title */
.glow-title {
    font-size: 48px;
    font-weight: bold;
    color: #ffffff;
    text-align: center;
    animation: title-glow 3s infinite alternate;
    margin-top: 40px;
    position: relative;
}
.glow-title::after {
    content: "";
    display: block;
    width: 180px;
    height: 3px;
    background: linear-gradient(90deg, #00bfff, #ffd700, #00ffff);
    margin: 10px auto 0;
    border-radius: 2px;
    box-shadow: 0 0 20px #00ffff;
}

/* Subtitle */
.subtitle {
    text-align: center;
    font-size: 20px;
    color: #dcdcdc;
    margin-top: 10px;
    margin-bottom: 60px;
    font-weight: bold;
    text-shadow: 0 0 10px #00bfff, 0 0 20px #00bfff;
}

/* Glow Box */
.glow-box {
    position: relative;
    border-radius: 20px;
    overflow: hidden;
    border: 3px solid #00ffff;
    box-shadow: 0 0 20px rgba(0, 255, 255, 0.25);
    animation: fadeIn 1s ease-out;
    background-color: rgba(0,0,0,0.1); 
    margin-bottom: 20px; 
    padding: 20px;
}
.glow-box::before {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, #00ffff, #00bfff, #ffd700, #00ffff);
    background-size: 300% 300%;
    animation: gradientFlow 8s ease infinite;
    opacity: 0.10;
}
.glow-box-content {
    position: relative;
}

.glow-box h3 {
    font-size: 24px;
    color: #ffffff;
    font-weight: 700;
    text-shadow: 0 0 8px #00bfff;
    margin-bottom: 15px;
}

.glow-box p, .glow-box li, .glow-box b {
    color: #f2f2f2;
    font-size: 1.0em;
    line-height: 1.7;
    word-wrap: break-word; 
    overflow-wrap: break-word;
}
.glow-box p {
    word-break: break-word;
    white-space: pre-wrap;
}

/* Metric Box Styling */
[data-testid="stMetric"] {
    background-color: rgba(0, 255, 255, 0.05); 
    border: 2px solid #00ffff; 
    border-radius: 15px; 
    padding: 15px !important; 
    box-shadow: 0 0 15px rgba(0, 255, 255, 0.4), 0 0 25px rgba(0, 255, 255, 0.3);
    text-align: center;
    transition: all 0.3s ease;
}

[data-testid="stMetric"]:hover {
    transform: scale(1.03);
    box-shadow: 0 0 25px rgba(0, 255, 255, 0.7), 0 0 40px rgba(0, 255, 255, 0.5);
}

[data-testid="stMetricLabel"] {
    color: #00ffff; 
    font-size: 2.5em !important;
    font-weight: bold; 
    text-shadow: 0 0 10px #00ffff; 
}

[data-testid="stMetricValue"] {
    color: #ffffff;
    font-size: 2.5em !important;
    font-weight: bold; 
    text-shadow: none;
    white-space: normal; 
    overflow-wrap: break-word; 
    word-break: break-word;
}

/* AI Explanation Content */
.ai-explanation-content {
    max-height: 350px; 
    overflow-y: auto; 
    padding: 10px;
    background-color: rgba(0,0,0,0.2);
    border-radius: 10px;
    border: 1px solid rgba(0, 255, 255, 0.2);
}
.ai-explanation-content::-webkit-scrollbar { width: 10px; }
.ai-explanation-content::-webkit-scrollbar-track { background: rgba(0,0,0,0.2); border-radius: 10px; }
.ai-explanation-content::-webkit-scrollbar-thumb { background: #00ffff; border-radius: 10px; }
.ai-explanation-content::-webkit-scrollbar-thumb:hover { background: #00bfff; }

/* Red Alert Box */
.alert-box-red {
    position: relative;
    border-radius: 15px;
    overflow: hidden;
    border: 2px solid #ff0000;
    box-shadow: 0 0 25px rgba(255, 0, 0, 0.4);
    animation: fadeIn 1s ease-out;
    background-color: rgba(20,0,0,0.5);
    padding: 15px;
    margin-bottom: 20px;
    text-align: center;
    font-size: 18px;
    font-weight: bold;
    color: #ffffff;
    text-shadow: 0 0 10px #ff0000;
}

/* Yellow Warning Box */
.alert-box-yellow {
    position: relative;
    border-radius: 15px;
    overflow: hidden;
    border: 2px solid #ffd700;
    box-shadow: 0 0 25px rgba(255, 215, 0, 0.4);
    animation: fadeIn 1s ease-out;
    background-color: rgba(40,35,0,0.5);
    padding: 15px;
    margin-bottom: 20px;
    text-align: center;
    font-size: 18px;
    font-weight: bold;
    color: #ffffff;
    text-shadow: 0 0 10px #ffd700;
}

/* Sidebar Styling */
[data-testid="stSidebar"] {
    background-color: #050505;
    border-right: 2px solid #00ffff;
    box-shadow: 0 0 20px rgba(0, 255, 255, 0.2);
}
[data-testid="stSidebar"] h3 {
    color: #00ffff;
    text-shadow: 0 0 10px #00ffff;
}

/* Custom label for Selectbox */
.custom-label-select {
    font-size: 30px !important;
    font-weight: bold !important; 
    color: #00ffff !important; 
    text-shadow: 0 0 10px #00ffff; 
    padding-bottom: 10px; 
}

.stSelectbox > div {
    background-color: #111;
    border: 1px solid #00bfff;
    border-radius: 10px;
    color: #F0F0F0;
    padding: 5px; 
}
.stSelectbox [data-baseweb="select"] {
    background-color: transparent;
    border: none;
    color: #F0F0F0;
}
.stSelectbox [data-baseweb="select"] > div:first-child {
    color: #F0F0F0; 
}

[data-testid="stSlider"] {
    border: 1px solid #00bfff;
    border-radius: 10px;
    padding: 10px 15px;
    background-color: rgba(0, 255, 255, 0.05);
}
.stSlider label {
    font-size: 1.1em;
    font-weight: bold;
    color: #00ffff;
    text-shadow: 0 0 5px #00ffff;
}

/* Dataframe Styling */
.stDataFrame {
    border: 3px solid #00ffff; 
    border-radius: 10px;
    animation: border-pulse-glow 2.5s infinite ease-in-out; 
    background-color: rgba(0,0,0,0.1); 
}
.stDataFrame table {
    background-color: transparent !important;
}
thead tr th {
    background-color: #00bfff !important; 
    color: black !important; 
    font-weight: bold !important;
    text-shadow: none !important; 
    border-bottom: 2px solid #00ffff; 
    font-size: 1.2em; 
}
tbody tr {
    background-color: rgba(17, 17, 17, 0.8) !important; 
    color: #f2f2f2 !important; 
    font-size: 1.2em !important;
    line-height: 2.0 !important;
}
tbody tr td {
    padding: 12px 8px !important;
}
tbody tr:nth-child(even) {
    background-color: rgba(0, 0, 0, 0.7) !important; 
}
tbody tr:hover {
    background-color: #003333 !important; 
    color: #ffffff !important;
    box-shadow: 0 0 10px rgba(0, 255, 255, 0.4); 
}
.stDataFrame div[data-testid="stHorizontalBlock"] > div {
    scrollbar-color: #00ffff #333; 
}
</style>
""", unsafe_allow_html=True)

# Title and Subtitle
st.markdown('<div class="glow-title">🔥 Live Portfolio Risk Simulator</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Live Portfolio Stress Intelligence, Exposure Analytics & Explainable Decisions</div>', unsafe_allow_html=True)

# Initialize session state for portfolio
if 'portfolio_initialized' not in st.session_state:
    st.session_state.portfolio_initialized = False
    st.session_state.portfolio_df = None
    st.session_state.portfolio_history = []
    st.session_state.decision_log = []
    st.session_state.market_history = []

# =====================================================
# RISK LIMITS CONFIGURATION
# =====================================================
RISK_LIMITS = {
    'max_sector_exposure': 0.35,  # 35%
    'max_portfolio_drawdown': 0.08,  # 8%
    'max_cvar_threshold': 100000,  # ₹1 lakh
    'max_daily_turnover': 0.15,  # 15%
}

# =====================================================
# HELPER FUNCTIONS
# =====================================================

# VADER Sentiment Analyzer
sentiment_analyzer = SentimentIntensityAnalyzer()

@st.cache_data(ttl=600)
def fetch_news_headlines():
    """Fetches real-time financial news headlines using yfinance"""
    try:
        nifty_ticker = yf.Ticker("^NSEI")
        sensex_ticker = yf.Ticker("^BSESN")
        
        nifty_news = nifty_ticker.news if nifty_ticker.news else []
        sensex_news = sensex_ticker.news if sensex_ticker.news else []
        
        all_news = nifty_news + sensex_news
        
        headlines = []
        for item in all_news:
            if isinstance(item, dict) and 'title' in item:
                headlines.append(item['title'])
        
        if not headlines:
            return ["No recent news found for Nifty or Sensex."]
            
        return headlines

    except Exception as e:
        st.error(f"yfinance news Error: {str(e)}. Using empty list.")
        return []

def analyze_real_sentiment(headlines_list):
    """Analyzes headlines using VADER and returns average score and mood"""
    if not headlines_list:
        return 0.0, "Neutral"

    total_score = 0
    for headline in headlines_list:
        total_score += sentiment_analyzer.polarity_scores(headline)['compound']
    
    avg_score = total_score / len(headlines_list)

    if avg_score >= 0.05:
        mood = "Optimistic"
    elif avg_score <= -0.05:
        mood = "Fearful"
    else:
        mood = "Neutral"
        
    return avg_score, mood

def format_pl_with_arrow(percent):
    if percent > 0:
        return f"🔺 {percent:.2f}%"
    elif percent < 0:
        return f"🔻 {percent:.2f}%"
    else:
        return f"{percent:.2f}%"

# =====================================================
# NEW: MARKET VAR/CVAR FROM NIFTY 50
# =====================================================
@st.cache_data(ttl=600)
def fetch_nifty_data():
    """Fetch NIFTY 50 historical data"""
    try:
        nifty = yf.Ticker("^NSEI")
        hist = nifty.history(period="1mo")
        if not hist.empty:
            return hist['Close'].values
        return None
    except:
        return None

def calculate_market_var_cvar(nifty_prices, confidence=0.95):
    """Calculate market VaR and CVaR from NIFTY 50 returns"""
    if nifty_prices is None or len(nifty_prices) < 2:
        return 0, 0
    
    returns = np.diff(nifty_prices) / nifty_prices[:-1]
    
    var = np.percentile(returns, (1 - confidence) * 100)
    cvar = returns[returns <= var].mean() if len(returns[returns <= var]) > 0 else var
    
    return abs(var), abs(cvar)

# =====================================================
# ROLLING VAR/CVAR CALCULATIONS
# =====================================================
def calculate_var_cvar(returns, confidence=0.95):
    """Calculate Value at Risk and Conditional VaR"""
    if len(returns) < 2:
        return 0, 0
    
    var = np.percentile(returns, (1 - confidence) * 100)
    cvar = returns[returns <= var].mean() if len(returns[returns <= var]) > 0 else var
    
    return abs(var), abs(cvar)

def calculate_rolling_metrics(portfolio_history):
    """Calculate rolling VaR, CVaR, volatility, and max drawdown"""
    if len(portfolio_history) < 2:
        return {
            'var': 0,
            'cvar': 0,
            'volatility': 0,
            'max_drawdown': 0,
            'volatility_label': 'Low'
        }
    
    values = [h['total_value'] for h in portfolio_history]
    returns = np.diff(values) / values[:-1]
    
    var, cvar = calculate_var_cvar(returns)
    volatility = np.std(returns) if len(returns) > 0 else 0
    
    # Calculate max drawdown
    cummax = np.maximum.accumulate(values)
    drawdown = (values - cummax) / cummax
    max_drawdown = abs(np.min(drawdown)) if len(drawdown) > 0 else 0
    
    # Volatility label
    if volatility > 0.03:
        vol_label = "High"
    elif volatility > 0.015:
        vol_label = "Medium"
    else:
        vol_label = "Low"
    
    return {
        'var': var * values[-1] if len(values) > 0 else 0,
        'cvar': cvar * values[-1] if len(values) > 0 else 0,
        'volatility': volatility,
        'max_drawdown': max_drawdown,
        'volatility_label': vol_label
    }
def classify_instrument(ticker, info):
    t = ticker.upper()

    # ---------- INDEX ----------
    if t.startswith("^"):
        return "Index"

    # ---------- FUTURES ----------
    if "FUT" in t:
        return "Derivatives"

    # ---------- OPTIONS ----------
    if t.endswith("CE") or t.endswith("PE"):
        return "Derivatives"

    # ---------- ETF (INDIA-SAFE LOGIC) ----------
    if (
        "BEES" in t or
        "ETF" in t or
        t in ["GOLDBEES.NS", "SILVERBEES.NS"] or
        "NIFTY" in t or
        "SENSEX" in t
    ):
        return "ETF"

    # ---------- DEFAULT: EQUITY ----------
    return info.get("sector", "Equity")
# =====================================================
# MARKET REGIME DETECTION
# =====================================================
def detect_market_regime(volatility, sentiment_score, max_drawdown):
    """Detect current market regime based on metrics"""
    if max_drawdown > 0.07 or (volatility > 0.03 and sentiment_score < -0.1):
        return "🚨 CRISIS MODE", "crisis"
    elif volatility > 0.025 or sentiment_score < -0.05:
        return "⚠️ HIGH VOLATILITY", "high_vol"
    else:
        return "✅ NORMAL", "normal"

# =====================================================
# RISK BREACH ENGINE
# =====================================================
def check_risk_limits(portfolio_df, portfolio_history, cvar):
    """Check if any risk limits are breached"""
    breaches = []
    
    # Check sector exposure
    sector_exposure = portfolio_df.groupby('Sector')['Value'].sum() / portfolio_df['Value'].sum()
    max_exposure = sector_exposure.max()
    max_sector = sector_exposure.idxmax()
    
    if max_exposure > RISK_LIMITS['max_sector_exposure']:
        breaches.append({
            'type': 'SECTOR EXPOSURE',
            'metric': f"{max_sector} = {max_exposure*100:.1f}%",
            'limit': f"{RISK_LIMITS['max_sector_exposure']*100:.0f}%",
            'severity': 'HIGH'
        })
    
    # Check drawdown
    if len(portfolio_history) >= 2:
        values = [h['total_value'] for h in portfolio_history]
        cummax = np.maximum.accumulate(values)
        current_drawdown = abs((values[-1] - cummax[-1]) / cummax[-1])
        
        if current_drawdown > RISK_LIMITS['max_portfolio_drawdown']:
            breaches.append({
                'type': 'PORTFOLIO DRAWDOWN',
                'metric': f"{current_drawdown*100:.1f}%",
                'limit': f"{RISK_LIMITS['max_portfolio_drawdown']*100:.0f}%",
                'severity': 'CRITICAL'
            })
    
    # Check CVaR
    if cvar > RISK_LIMITS['max_cvar_threshold']:
        breaches.append({
            'type': 'CVaR THRESHOLD',
            'metric': f"₹{cvar:,.0f}",
            'limit': f"₹{RISK_LIMITS['max_cvar_threshold']:,.0f}",
            'severity': 'HIGH'
        })
    
    return breaches

# =====================================================
# DECISION TRACE LOGGER
# =====================================================
def log_decision(action_type, reasons, portfolio_value):
    """Log AI decisions with explanations"""
    decision = {
        'timestamp': datetime.now().strftime("%H:%M:%S"),
        'action': action_type,
        'reasons': reasons,
        'portfolio_value': portfolio_value
    }
    st.session_state.decision_log.append(decision)
    # Keep only last 10 decisions
    if len(st.session_state.decision_log) > 10:
        st.session_state.decision_log.pop(0)

def display_decision_trace():
    """Display decision trace in UI"""
    if not st.session_state.decision_log:
        return
    
    st.markdown('<div class="subtitle" style="font-size: 30px;">🔍 Decision Trace (Explainability)</div>', unsafe_allow_html=True)
    
    for decision in reversed(st.session_state.decision_log[-3:]):  # Show last 3
        reasons_html = "<br>".join([f"• {r}" for r in decision['reasons']])
        trace_html = f"""
        <div class="glow-box">
          <div class="glow-box-content">
            <h3>⏰ {decision['timestamp']} - {decision['action']}</h3>
            <p><b>Portfolio Value:</b> ₹{decision['portfolio_value']:,.0f}</p>
            <p><b>Reasons:</b><br>{reasons_html}</p>
          </div>
        </div>
        """
        st.markdown(trace_html, unsafe_allow_html=True)

# =====================================================
# NEW: MARKET RISK ATTRIBUTION ANALYSIS
# =====================================================
def generate_risk_attribution_analysis(portfolio_var, portfolio_cvar, market_var, market_cvar, 
                                      portfolio_value, regime_label, drawdown):
    """Generate AI-powered risk attribution analysis comparing portfolio vs market risk"""
    
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""You are a senior market risk analyst at a global investment bank.

Given:
- Portfolio VaR (95%): ₹{portfolio_var:,.0f} ({(portfolio_var/portfolio_value)*100:.2f}% of portfolio)
- Portfolio CVaR (95%): ₹{portfolio_cvar:,.0f} ({(portfolio_cvar/portfolio_value)*100:.2f}% of portfolio)
- Market VaR (95%) from NIFTY 50: {market_var*100:.2f}% (implied daily return risk)
- Market CVaR (95%) from NIFTY 50: {market_cvar*100:.2f}% (tail risk)
- Current Portfolio Value: ₹{portfolio_value:,.0f}
- Market Regime: {regime_label}
- Recent Portfolio Drawdown: {drawdown*100:.2f}%

Explain clearly:
1. Whether current portfolio risk is primarily driven by:
   (a) Systematic market risk
   (b) Idiosyncratic portfolio construction risk
   (c) A combination of both

2. Compare portfolio VaR vs market-implied VaR and interpret the difference.

3. State what this implies for risk management:
   - Should exposure be reduced?
   - Is hedging more appropriate than rebalancing?
   - Is the portfolio behaving defensively or aggressively vs the market?

Keep the explanation concise, professional, and suitable for a risk committee.
Do NOT give trading advice. Focus on risk attribution and governance.
Limit response to 120–150 words. Explain in very human language so that everyone can undestand."""

    try:
        response = model.generate_content(

            contents=prompt
        )
        return response.text.strip()
    except Exception as e:
        return f"Risk attribution analysis unavailable: {str(e)}"

# =====================================================
# PORTFOLIO MANAGEMENT FUNCTIONS
# =====================================================

def update_portfolio_prices(df):
    df['Price'] = df['Price'] * (1 + np.random.uniform(-0.01, 0.01, len(df)))
    df['Value'] = df['Price'] * df['Quantity']
    return df

# Stress Scenarios
stress_scenarios = {
    "Tech Crash": {"Technology": -0.05, "Finance": -0.02, "Healthcare": -0.01},
    "Fed Hike": {"Finance": -0.04, "Technology": -0.02, "Energy": -0.01},
    "Oil Surge": {"Energy": -0.06, "Consumer": -0.02},
    "Market Optimism": {"Technology": 0.03, "Finance": 0.02, "Healthcare": 0.01},
    "Global Recession": {"Technology": -0.07, "Finance": -0.06,"Healthcare": -0.03,"Energy": -0.05,"Consumer": -0.04,"Industrial": -0.06},
    "Pandemic Outbreak": {"Healthcare": 0.05,"Technology": 0.02,"Consumer": -0.05,"Industrial": -0.06,"Finance": -0.03,"Energy": -0.04}
}

def apply_cumulative_stress(df, scenario):
    df_copy = df.copy()
    if scenario in stress_scenarios:
        for sector, pct in stress_scenarios[scenario].items():
            df_copy.loc[df_copy['Sector'] == sector, 'Price'] *= (1 + pct)
    df_copy['Value'] = df_copy['Price'] * df_copy['Quantity']
    return df_copy

def generate_scenario_narrative(scenario):
    if scenario in stress_scenarios:
        narrative = f"<h3>📝 Stress Scenario Applied: {scenario}</h3><b>Impact by sector:</b><ul>"
        for sector, pct in stress_scenarios[scenario].items():
            arrow = "🔺" if pct > 0 else "🔻"
            narrative += f"<li>{sector}: {arrow} {abs(pct * 100):.2f}%</li>"
        narrative += "</ul>"
        return narrative
    return "<p>No stress scenario applied.</p>"

def run_monte_carlo(df, iterations=50):
    simulated = []
    for _ in range(iterations):
        temp = df.copy()
        temp['Price'] = temp['Price'] * (1 + np.random.normal(0, 0.01, len(temp)))
        temp['Value'] = temp['Price'] * temp['Quantity']
        simulated.append(temp['Value'].sum())
    return simulated

# Gemini AI Client
model = genai.GenerativeModel("gemini-2.5-flash")

def generate_gemini_risk_narration(portfolio_df, scenario, monte_carlo_results, sentiment, regime, breaches):
    sector_summary = portfolio_df.groupby('Sector').agg(
        total_value=('Value', 'sum'),
        num_stocks=('Stock', 'count')
    ).reset_index()
    summary_text = ""
    for _, row in sector_summary.iterrows():
        summary_text += f"- {row['Sector']}: {row['num_stocks']} stocks, total value ₹{row['total_value']:.2f}\n"
    
    avg_sim = np.mean(monte_carlo_results)
    
    breach_text = ""
    if breaches:
        breach_text = "\n\nRISK BREACHES DETECTED:\n"
        for b in breaches:
            breach_text += f"- {b['type']}: {b['metric']} (Limit: {b['limit']})\n"
    
    prompt = f"""
You are a financial analyst for Indian stock market. Portfolio summary:
{summary_text}
Stress Scenario: {scenario}
Monte Carlo Avg Portfolio Value: ₹{avg_sim:,.2f}
Market Sentiment: {sentiment}
Market Regime: {regime}{breach_text}

Explain:
- Which sectors are most at risk
- Expected portfolio movement
- Strategic advice considering the market regime
- Specific actions recommended given any risk breaches

Write in a professional, concise way for Indian stock market. Provide actionable advice. Keep it under 200 words.
"""
    response = model.generate_content(
        contents=prompt
    )
    return response.text.strip()

def agentic_ai_rebalance_llm(portfolio_df, sector_risk, monte_carlo_avg, regime, breaches, can_rebalance):
    sector_summary = portfolio_df.groupby('Sector').agg(
        total_value=('Value', 'sum'),
        num_stocks=('Stock', 'count')
    ).reset_index()

    summary_text = ""
    for _, row in sector_summary.iterrows():
        risk = sector_risk.get(row['Sector'], "Moderate Risk")
        summary_text += f"- {row['Sector']}: {row['num_stocks']} stocks, total value ₹{row['total_value']:.2f}, Risk: {risk}\n"

    action_constraint = ""
    if not can_rebalance:
        action_constraint = "\n\nIMPORTANT: Risk limits breached. You can ONLY recommend HEDGING strategies. NO rebalancing allowed."
    
    breach_text = ""
    if breaches:
        breach_text = "\n\nActive Risk Breaches:\n"
        for b in breaches:
            breach_text += f"- {b['type']}: {b['metric']} exceeds {b['limit']}\n"

    prompt = f"""
You are an expert financial AI advisor for Indian markets.
Portfolio summary:
{summary_text}
Monte Carlo Avg: ₹{monte_carlo_avg:,.2f}
Market Regime: {regime}{breach_text}{action_constraint}

Provide specific, actionable suggestions:
- Exact ETFs, bonds, or hedging instruments (real Indian market)
- Which sectors to hedge with specific instruments
- Concrete steps for immediate action

Keep output under 200 words. Be specific and real-time actionable.
"""
    response = model.generate_content(
        contents=prompt
    )
    return response.text.strip()

def assign_sector_risk(sectors):
    risk_map = {}
    for s in sectors:
        risk_map[s] = random.choice(["Low Risk", "Moderate Risk", "High Risk"])
    return risk_map

def assign_sector_risk_numeric(sectors, portfolio_df):
    risk_numeric = {}
    for sector in sectors:
        sector_prices = portfolio_df.loc[portfolio_df['Sector'] == sector, 'Price']
        volatility = sector_prices.std() / sector_prices.mean() if len(sector_prices) > 1 else 0
        risk_score = round(min(max(volatility * 10, 0), 1), 2)
        risk_numeric[sector] = risk_score
    return risk_numeric

def parse_agentic_suggestion(agentic_text, portfolio_df, sector_risk_numeric):
    increase_sectors = []
    reduce_sectors = []
    text = agentic_text.lower()

    for sector in portfolio_df['Sector'].unique():
        sec_lower = sector.lower()
        if "increase" in text or "invest more" in text:
            if sec_lower in text:
                increase_sectors.append(sector)
        if "reduce" in text or "divest" in text:
            if sec_lower in text:
                reduce_sectors.append(sector)

    rebalanced_df = portfolio_df.copy()

    if not (increase_sectors or reduce_sectors):
        sorted_risk = sorted(sector_risk_numeric.items(), key=lambda x: x[1], reverse=True)
        reduce_sectors = [s[0] for s in sorted_risk[:2]]
        increase_sectors = [s[0] for s in sorted_risk[-2:]]

    if reduce_sectors and increase_sectors:
        shift_value = rebalanced_df.loc[rebalanced_df['Sector'].isin(reduce_sectors), 'Value'] * 0.10
        rebalanced_df.loc[rebalanced_df['Sector'].isin(reduce_sectors), 'Value'] -= shift_value
        distribute_value = shift_value.sum() / len(increase_sectors)
        for s in increase_sectors:
            rebalanced_df.loc[rebalanced_df['Sector'] == s, 'Value'] += distribute_value / rebalanced_df.loc[rebalanced_df['Sector'] == s].shape[0]

    rebalanced_df['Price'] = rebalanced_df['Value'] / rebalanced_df['Quantity']
    rebalanced_df['P/L %'] = ((rebalanced_df['Value'] - portfolio_df['Value']) / portfolio_df['Value']) * 100
    return rebalanced_df

def apply_hedge(portfolio_df, sector_risk_numeric):
    hedged_df = portfolio_df.copy()
    hedge_allocation = 0.05

    high_risk_sectors = [s for s, r in sector_risk_numeric.items() if r > 0.7]
    
    if high_risk_sectors:
        for s in high_risk_sectors:
            hedged_df.loc[hedged_df['Sector'] == s, 'Value'] *= (1 - hedge_allocation)
        
        hedge_value = portfolio_df['Value'].sum() * hedge_allocation * len(high_risk_sectors) / len(portfolio_df['Sector'].unique())
        hedge_row = pd.DataFrame([{
            'Stock': 'GOLD_HEDGE',
            'Sector': 'Hedge',
            'Quantity': 1,
            'Price': hedge_value,
            'Value': hedge_value,
            'Initial Price': hedge_value
        }])
        hedged_df = pd.concat([hedged_df, hedge_row], ignore_index=True)
    
    return hedged_df

# =====================================================
# USER INPUT: PORTFOLIO BUILDER
# =====================================================

st.sidebar.markdown("## 📊 Portfolio Builder")
st.sidebar.markdown("---")

num_stocks = st.sidebar.number_input("Number of stocks to add:", min_value=1, max_value=50, value=5)

if not st.session_state.portfolio_initialized:
    st.sidebar.markdown("### Add Your Stocks")
    
    stock_inputs = []
    for i in range(num_stocks):
        with st.sidebar.expander(f"Stock {i+1}"):
            ticker = st.text_input(f"Ticker Symbol (e.g., RELIANCE.NS)", key=f"ticker_{i}")
            quantity = st.number_input(f"Quantity", min_value=1, value=10, key=f"qty_{i}")
            stock_inputs.append({'ticker': ticker, 'quantity': quantity})
    
    if st.sidebar.button("🚀 Initialize Portfolio"):
        portfolio_list = []
        with st.spinner("Fetching real-time prices..."):
            for stock_input in stock_inputs:
                if stock_input['ticker']:
                    try:
                        ticker_obj = yf.Ticker(stock_input['ticker'])
                        hist = ticker_obj.history(period="1d")
                        if not hist.empty:
                            price = round(hist['Close'][-1], 2)
                            info = ticker_obj.info
                            sector = classify_instrument(stock_input['ticker'], info)
                            
                            portfolio_list.append({
                                'Stock': stock_input['ticker'],
                                'Sector': sector,
                                'Quantity': stock_input['quantity'],
                                'Price': price,
                                'Initial Price': price
                            })
                        else:
                            st.sidebar.warning(f"Could not fetch data for {stock_input['ticker']}")
                    except Exception as e:
                        st.sidebar.error(f"Error fetching {stock_input['ticker']}: {str(e)}")
        
        if portfolio_list:
            st.session_state.portfolio_df = pd.DataFrame(portfolio_list)
            st.session_state.portfolio_df['Value'] = st.session_state.portfolio_df['Price'] * st.session_state.portfolio_df['Quantity']
            st.session_state.portfolio_initialized = True
            st.sidebar.success("✅ Portfolio initialized!")
            st.rerun()
        else:
            st.sidebar.error("No valid stocks added. Please try again.")

else:
    st.sidebar.success("✅ Portfolio Active")
    if st.sidebar.button("🔄 Reset Portfolio"):
        st.session_state.portfolio_initialized = False
        st.session_state.portfolio_df = None
        st.session_state.portfolio_history = []
        st.session_state.decision_log = []
        st.session_state.market_history = []
        st.rerun()

# If portfolio not initialized, show instructions
if not st.session_state.portfolio_initialized:
    st.info("👈 Please build your portfolio using the sidebar to begin.")
    st.stop()

# Get portfolio from session state
portfolio_df = st.session_state.portfolio_df.copy()

# =====================================================
# MAIN DASHBOARD
# =====================================================

# Top summary metrics placeholders
col1, col2, col3, col4 = st.columns(4)
total_invested_placeholder = col1.empty()
current_value_placeholder = col2.empty()
percent_change_placeholder = col3.empty()
sentiment_placeholder = col4.empty()

# Risk Metrics Row
col5, col6, col7, col8 = st.columns(4)
var_placeholder = col5.empty()
cvar_placeholder = col6.empty()
drawdown_placeholder = col7.empty()
regime_placeholder = col8.empty()

# NEW: Portfolio VaR/CVaR Percentage Row
col9, col10 = st.columns(2)
#var_pct_placeholder = col9.empty()
#cvar_pct_placeholder = col10.empty()
market_var_placeholder = col9.empty()
market_cvar_placeholder = col10.empty()

# NEW: Market Risk Percentage Row
#col13, col14, col15, col16 = st.columns(4)
#market_var_pct_placeholder = col13.empty()
#market_cvar_pct_placeholder = col14.empty()
#placeholder_15 = col15.empty()
#placeholder_16 = col16.empty()

# Risk breach alert placeholder
risk_breach_alert = st.empty()

# NEW: Risk Attribution Analysis placeholder
risk_attribution_box = st.empty()

price_table = st.empty()
sector_risk_table = st.empty()
portfolio_chart = st.empty()

# Scenario selection
st.markdown('<div class="custom-label-select">Select Stress Scenario:</div>', unsafe_allow_html=True)
scenario_select = st.selectbox(" ", ["None"] + list(stress_scenarios.keys()), label_visibility="collapsed")

scenario_narrative_box = st.empty()
llm_explanation_box = st.empty()
agentic_ai_box = st.empty()

# Decision trace section
decision_trace_container = st.container()

# Risk dashboard and comparison
risk_dashboard_placeholder = st.container()
comparison_table_placeholder = st.container()
sector_risk_numeric_placeholder = st.container()

# =====================================================
# MAIN LOOP
# =====================================================

update_interval = 10
previous_scenario = None
monte_carlo_results = []
agentic_text = ""
llm_text = "No scenario selected."
sector_risk = {}
rebalanced_df = portfolio_df.copy()
hedged_df = portfolio_df.copy()

while True:
    # Update portfolio prices
    portfolio_df = update_portfolio_prices(portfolio_df)
    
    # Store in history for rolling calculations
    st.session_state.portfolio_history.append({
        'timestamp': datetime.now(),
        'total_value': portfolio_df['Value'].sum()
    })
    
    # Keep only last 100 records
    if len(st.session_state.portfolio_history) > 100:
        st.session_state.portfolio_history.pop(0)
    
    # Calculate rolling metrics
    rolling_metrics = calculate_rolling_metrics(st.session_state.portfolio_history)
    portfolio_value = portfolio_df['Value'].sum()

    var_pct = (rolling_metrics['var'] / portfolio_value) * 100 if portfolio_value > 0 else 0
    cvar_pct = (rolling_metrics['cvar'] / portfolio_value) * 100 if portfolio_value > 0 else 0

    
    # NEW: Fetch NIFTY data and calculate market VaR/CVaR
    nifty_prices = fetch_nifty_data()
    market_var_pct, market_cvar_pct = calculate_market_var_cvar(nifty_prices)
    portfolio_value = portfolio_df['Value'].sum()

    market_var_amt = market_var_pct * portfolio_value
    market_cvar_amt = market_cvar_pct * portfolio_value

    
    # Get market sentiment
    real_headlines = fetch_news_headlines()
    sentiment_score, market_mood = analyze_real_sentiment(real_headlines)
    
    # Detect market regime
    regime_label, regime_type = detect_market_regime(
        rolling_metrics['volatility'],
        sentiment_score,
        rolling_metrics['max_drawdown']
    )
    
    # Check risk breaches
    risk_breaches = check_risk_limits(
        portfolio_df,
        st.session_state.portfolio_history,
        rolling_metrics['cvar']
    )
    
    # Determine if rebalancing is allowed
    can_rebalance = len(risk_breaches) == 0
    
    # Display risk breach alert
    if risk_breaches:
        breach_html = '<div class="alert-box-red">🚨 RISK LIMIT BREACH DETECTED<br>'
        for breach in risk_breaches:
            breach_html += f"<br><b>{breach['type']}:</b> {breach['metric']} (Limit: {breach['limit']})"
        breach_html += '<br><br>⚠️ Action restricted to hedging only.</div>'
        risk_breach_alert.markdown(breach_html, unsafe_allow_html=True)
    else:
        risk_breach_alert.empty()
    
    # NEW: Generate Risk Attribution Analysis
    if len(st.session_state.portfolio_history) >= 2:
        risk_attribution_text = generate_risk_attribution_analysis(
            rolling_metrics['var'],
            rolling_metrics['cvar'],
            market_var_pct,
            market_cvar_pct,
            portfolio_df['Value'].sum(),
            regime_label,
            rolling_metrics['max_drawdown']
        )
        
        attribution_html = f"""
        <div class="glow-box">
          <div class="glow-box-content">
            <h3>📊 Market Risk Attribution Analysis</h3>
            <div class="ai-explanation-content">
                <p>{risk_attribution_text}</p>
            </div>
          </div>
        </div>
        """
        risk_attribution_box.markdown(attribution_html, unsafe_allow_html=True)
    
    # Check if scenario changed
    if scenario_select != previous_scenario:
        previous_scenario = scenario_select
        portfolio_stressed = portfolio_df.copy()
        
        risk_dashboard_placeholder.empty()
        comparison_table_placeholder.empty()
        sector_risk_numeric_placeholder.empty()

        if scenario_select != "None":
            # Apply stress scenario
            portfolio_stressed = apply_cumulative_stress(portfolio_stressed, scenario_select)
            
            # Monte Carlo
            monte_carlo_results = run_monte_carlo(portfolio_stressed)
            monte_carlo_avg = np.mean(monte_carlo_results)
            
            # Sector risk
            sector_risk_numeric = assign_sector_risk_numeric(portfolio_stressed['Sector'].unique(), portfolio_stressed)
            sector_risk = assign_sector_risk(portfolio_stressed['Sector'].unique())
            
            # Gemini AI Risk Explanation
            llm_text = generate_gemini_risk_narration(
                portfolio_stressed, scenario_select, monte_carlo_results,
                market_mood, regime_label, risk_breaches
            )
            
            # Agentic AI Suggestions
            agentic_text = agentic_ai_rebalance_llm(
                portfolio_stressed, sector_risk, monte_carlo_avg,
                regime_label, risk_breaches, can_rebalance
            )
            
            # Apply rebalancing only if allowed
            if can_rebalance:
                rebalanced_df = parse_agentic_suggestion(agentic_text, portfolio_stressed, sector_risk_numeric)
            else:
                rebalanced_df = portfolio_stressed.copy()
            
            # Always apply hedging
            hedged_df = apply_hedge(rebalanced_df, sector_risk_numeric)
            
            # Display sector risk scores
            with sector_risk_numeric_placeholder.container():
                st.markdown('<div class="subtitle" style="font-size: 30px;">📊 Sector Risk Numeric Scores</div>', unsafe_allow_html=True)
                risk_df = pd.DataFrame(list(sector_risk_numeric.items()), columns=['Sector', 'Risk Score'])
                st.dataframe(risk_df)
            
            # Display comparison
            with comparison_table_placeholder.container():
                comparison_df = portfolio_stressed[['Stock','Sector','Quantity','Price','Value']].copy()
                hedged_df_comparison = hedged_df[hedged_df['Stock'] != 'GOLD_HEDGE']
                
                comparison_df = comparison_df.merge(
                    hedged_df_comparison[['Stock','Price','Value']],
                    on='Stock',
                    suffixes=('_Before','_After')
                )
                comparison_df['P/L %'] = ((comparison_df['Value_After'] - comparison_df['Value_Before']) / comparison_df['Value_Before']) * 100

                st.markdown('<div class="subtitle" style="font-size: 30px;">🔄 Before vs After (Agentic AI + Hedging)</div>', unsafe_allow_html=True)
                st.dataframe(
                    comparison_df.style.format({
                        "Price_Before": "{:.2f}", "Price_After": "{:.2f}", 
                        "Value_Before": "{:.2f}", "Value_After": "{:.2f}", "P/L %": "{:.2f}%"
                    }).background_gradient(cmap='RdYlGn', subset=['P/L %'])
                )
            
            # Display risk dashboard
            with risk_dashboard_placeholder.container():
                st.markdown('<div class="subtitle" style="font-size: 30px; text-shadow: 0 0 15px #00bfff;">📊 Portfolio Manager Risk Dashboard</div>', unsafe_allow_html=True)
                
                sector_summary = hedged_df.groupby('Sector').agg(total_value=('Value', 'sum')).reset_index()
                st.dataframe(sector_summary.style.background_gradient(cmap='Reds', subset=['total_value']))
                
                mc_col1, mc_col2, mc_col3 = st.columns(3)
                mc_col1.metric("Monte Carlo Avg", f"₹{np.mean(monte_carlo_results):,.2f}")
                mc_col2.metric("Monte Carlo Max", f"₹{np.max(monte_carlo_results):,.2f}")
                mc_col3.metric("Monte Carlo Min", f"₹{np.min(monte_carlo_results):,.2f}")
                
                total_value_before = portfolio_df['Value'].sum()
                total_value_after_hedge = hedged_df['Value'].sum()
                st.metric("Value After Hedging", f"₹{total_value_after_hedge:,.2f}", 
                         f"{((total_value_after_hedge - total_value_before)/total_value_before)*100:.2f}%")
                
                fig = px.bar(hedged_df, x='Stock', y='Value', color='Sector', text='Value',
                           title="📊 Portfolio Value After Hedging", template="plotly_dark")
                fig.update_layout(
                    paper_bgcolor='rgba(0,0,0,0)', 
                    plot_bgcolor='rgba(0, 255, 255, 0.05)', 
                    font_color="#00ffff"
                )
                st.plotly_chart(fig, use_container_width=True)

        else:
            llm_text = "No scenario selected."
            agentic_text = "No scenario selected."
    
    # Update sector risk table
    sector_risk = assign_sector_risk(portfolio_df['Sector'].unique())
    sector_risk_df = pd.DataFrame(list(sector_risk.items()), columns=['Sector', 'Risk Level'])
    sector_risk_table.dataframe(
        sector_risk_df.style.apply(
            lambda x: ['background-color: #ff4d4d' if v == 'High Risk' 
                       else ('background-color: #ffd633' if v == 'Moderate Risk' 
                       else 'background-color: #66ff66') 
                       for v in x],
            subset=['Risk Level']
        )
    )
    
    # Update summary metrics
    total_invested = (portfolio_df['Quantity'] * portfolio_df['Initial Price']).sum()
    current_value = portfolio_df['Value'].sum()
    percent_change = ((current_value - total_invested) / total_invested) * 100
    
    total_invested_placeholder.metric("💰 Total Invested", f"₹{total_invested:,.2f}")
    current_value_placeholder.metric("📈 Current Value", f"₹{current_value:,.2f}")
    percent_change_placeholder.metric("⚡ P/L %", format_pl_with_arrow(percent_change))
    sentiment_placeholder.metric("🌐 Sentiment", f"{market_mood} ({round(sentiment_score, 2)})")
    
    # Update rolling risk metrics
    var_placeholder.metric("Portfolio VaR (95%)", f"₹{rolling_metrics['var']:,.0f}",f"{var_pct:.2f}%")
    cvar_placeholder.metric("Portfolio CVaR (95%)", f"₹{rolling_metrics['cvar']:,.0f}",f"{cvar_pct:.2f}%")
    drawdown_placeholder.metric("Max Drawdown", f"{rolling_metrics['max_drawdown']*100:.1f}%")
    regime_placeholder.metric("Market Regime", regime_label)
    
    # NEW: Display Portfolio VaR/CVaR Percentages
    #var_pct_placeholder.metric("Portfolio VaR %", f"{var_pct:.2f}%")
    #cvar_pct_placeholder.metric("Portfolio CVaR %", f"{cvar_pct:.2f}%")
    market_var_placeholder.metric("Market VaR (NIFTY)", f"₹{market_var_amt:,.0f}",f"{market_var_pct*100:.2f}%")
    market_cvar_placeholder.metric("Market CVaR (NIFTY)", f"₹{market_cvar_amt:,.0f}",f"{market_cvar_pct*100:.2f}%")
    
    # NEW: Display Market Risk Percentages
    #market_var_pct_placeholder.metric("Market VaR %", f"{market_var_pct*100:.2f}%")
    #market_cvar_pct_placeholder.metric("Market CVaR %", f"{market_cvar_pct*100:.2f}%")
    
    # Update portfolio table and chart
    price_table.dataframe(portfolio_df[['Stock', 'Sector', 'Quantity', 'Price', 'Value']])
    
    fig = px.bar(portfolio_df, x='Stock', y='Value', color='Sector', text='Value',
                title="📊 Live Portfolio Value by Stock", template="plotly_dark")
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)', 
        plot_bgcolor='rgba(0, 255, 255, 0.05)',
        font_color="#00ffff"
    )
    portfolio_chart.plotly_chart(fig, use_container_width=True)
    
    # Update scenario boxes
    if scenario_select != "None":
        scenario_html = f'<div class="glow-box"><div class="glow-box-content">{generate_scenario_narrative(scenario_select)}</div></div>'
        scenario_narrative_box.markdown(scenario_html, unsafe_allow_html=True)
        
        llm_html = f'<div class="glow-box"><div class="glow-box-content"><h3>🧠 Gemini AI Risk Explanation</h3><p>{llm_text}</p></div></div>'
        llm_explanation_box.markdown(llm_html, unsafe_allow_html=True)
        
        agentic_html = f'<div class="glow-box"><div class="glow-box-content"><h3>🤖 Agentic AI Suggestions</h3><p>{agentic_text}</p></div></div>'
        agentic_ai_box.markdown(agentic_html, unsafe_allow_html=True)
    else:
        scenario_narrative_box.markdown('<div class="glow-box"><div class="glow-box-content"><h3>📝 Scenario</h3><p>No stress scenario applied.</p></div></div>', unsafe_allow_html=True)
        llm_explanation_box.markdown('<div class="glow-box"><div class="glow-box-content"><h3>🧠 Gemini AI Risk Explanation</h3><p>No scenario selected.</p></div></div>', unsafe_allow_html=True)
        agentic_ai_box.markdown('<div class="glow-box"><div class="glow-box-content"><h3>🤖 Agentic AI Suggestions</h3><p>No scenario selected.</p></div></div>', unsafe_allow_html=True)
    
    # Display decision trace
    with decision_trace_container:
        display_decision_trace()
    
    time.sleep(update_interval)