# 🪙 Gold vs EGX30: Egypt EGP Devaluation Event Study (2020–2026)

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat&logo=Streamlit&logoColor=white)](https://streamlit.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Plotly](https://img.shields.io/badge/Plotly-3F4F75?style=flat&logo=plotly&logoColor=white)](https://plotly.com/)
[![Deployed](https://img.shields.io/badge/Deployed-Streamlit_Cloud-brightgreen.svg)](https://goldvsegx30-ezrziurlddmhmsy6eoyi2a.streamlit.app/)

## 📌 Live Demo

🚀 **Deployed Application**: [https://goldvsegx30-ezrziurlddmhmsy6eoyi2a.streamlit.app/](https://goldvsegx30-ezrziurlddmhmsy6eoyi2a.streamlit.app/)

## 📌 Overview

This interactive dashboard analyzes the performance of **Gold (EGP/gram)** versus **EGX30 Index** during three major Egyptian Pound devaluation events (2020–2026). The study answers critical questions for Egyptian investors navigating currency crises and inflation.

### Why This Matters
Egypt experienced three significant EGP devaluations between 2020 and 2026, eroding purchasing power and reshaping investment landscapes. This analysis helps investors understand:
- Which asset better preserves wealth during currency crises
- Historical recovery patterns after devaluation shocks
- Risk-adjusted performance metrics for portfolio construction
- Diversification benefits between gold and Egyptian equities

## 🎯 Key Findings

| Metric | Gold | EGX30 | Winner |
|--------|------|-------|--------|
| **Average 90-Day Return** | +32.7% | -5.1% | 🟡 Gold |
| **Annualised Volatility** | 29.5% | 20.1% | 🔵 EGX30 |
| **Maximum Drawdown** | -19.8% | -38.6% | 🟡 Gold |
| **Sharpe Ratio** | 0.788 | 0.450 | 🟡 Gold |
| **Sortino Ratio** | 0.85 | 0.52 | 🟡 Gold |
| **10,000 EGP (2020 → 2026)** | 98,316 EGP | 37,239 EGP | 🟡 Gold |

### Bottom Line
**Gold significantly outperformed EGX30 after each devaluation event**, delivering +32.7% average 90-day return vs. -5.1% for EGX30. However, EGX30 offers lower volatility, making it suitable for conservative investors. **Both assets dramatically outperformed holding cash in EGP**, which lost ~400% of its value against USD over the same period.

## 📁 Project Structure

```
GoldVsStocks_Egypt/
├── dashboard.py                    # Main Streamlit dashboard application
├── egx30.csv                       # EGX30 historical price data
├── requirements.txt                # Python dependencies
├── README.md                       # Project documentation
└── gold_vs_stocks_egypt1.ipynb    # Jupyter notebook with full analysis
```

## 🛠️ Technologies Used

- **Python 3.9+** - Core programming language
- **Streamlit** - Interactive web dashboard framework
- **Pandas/NumPy** - Data manipulation and analysis
- **Plotly** - Interactive visualizations
- **yfinance** - Real-time gold and forex data fetching
- **Scipy** - Statistical testing (t-tests)
- **Scikit-learn** - Portfolio optimization (planned)

## 📊 Dashboard Features

### 9 Interactive Tabs

| Tab | Features |
|-----|----------|
| **📈 Price & Returns** | Historical price chart, wealth growth visualization, devaluation event markers |
| **🔄 Correlation & Distributions** | Correlation matrix, rolling correlation (60-day), return distribution histograms |
| **📉 Risk Metrics** | Volatility comparison, rolling volatility (30-day), Sharpe/Sortino/Calmar ratios |
| **🎯 Portfolio Optimization** | Markowitz efficient frontier, optimal portfolio weights, Sharpe ratio maximization |
| **🔄 Recovery & Events** | 90-day normalized recovery curves, event returns bar charts, recovery speed analysis |
| **📊 Drawdown Analysis** | Historical drawdowns, current vs. maximum drawdown tracking |
| **📅 Price Statistics** | Monthly returns heatmap, year-by-year performance, win rate analysis |
| **📋 Event Data** | Devaluation event returns tables, statistical t-test results |
| **📝 Executive Summary** | Key findings, recommendations, limitations |

## 🔬 Event Study Methodology

### Devaluation Events Analyzed

| Event | Date | Context |
|-------|------|---------|
| **Devaluation 1** | 2022-03-21 | Russia-Ukraine shock, CBE floats EGP |
| **Devaluation 2** | 2023-01-11 | IMF deal devaluation |
| **Devaluation 3** | 2024-03-06 | Major 38% devaluation, rate hike +600 bps |

### Analysis Windows
- **1-day, 7-day, 30-day, 90-day** post-event returns
- **90-day normalized recovery curves** (Day 0 = 100)
- **Days to 95% recovery** analysis

## 📈 Key Visualizations

### 1. Price History Chart
Dual-axis plot showing Gold (EGP/gram) and EGX30 Index with vertical event markers and staggered labels to prevent overlap.

### 2. Event Returns Bar Chart
Comparative returns at 1d, 7d, 30d, and 90d windows across all three devaluation events.

### 3. Recovery Curves
Normalized price paths (Day 0 = 100) showing 90-day recovery patterns with 95% threshold lines.

### 4. Efficient Frontier
Markowitz mean-variance optimization showing risk-return tradeoff and optimal portfolio (Gold/EGX30 mix).

### 5. Risk Dashboard
Annualized volatility, maximum drawdown, and risk-adjusted ratios (Sharpe, Sortino, Calmar).

## 🖥️ Running the Dashboard

### Prerequisites
- Python 3.9 or higher
- pip package manager
- EGX30 data file (`egx30.csv`)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/LujainHesham/GoldVsEGX30.git
cd GoldVsEGX30
```

2. **Create a virtual environment (recommended)**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Prepare data files**
Ensure `egx30.csv` is in the root directory with columns:
- `Date` - Trading date (YYYY-MM-DD)
- `Price` - EGX30 closing price
- `Open`, `High`, `Low`, `Vol.`, `Change %` (optional)

5. **Run the dashboard**
```bash
streamlit run dashboard.py
```

6. **Access the app**
Open your browser to `http://localhost:8501`

### Data Sources
- **Gold Price**: `GC=F` (Gold Futures) × `USDEGP=X` (USD/EGP spot rate) via yfinance
- **EGX30**: Manually downloaded from Investing.com (CSV format)

## 📊 Results Summary

### Performance by Event

| Event | Gold 90-Day | EGX30 90-Day | Winner |
|-------|-------------|--------------|--------|
| March 2022 | +13.29% | -15.49% | 🟡 Gold |
| January 2023 | +20.00% | +9.55% | 🟡 Gold |
| March 2024 | +64.88% | -9.31% | 🟡 Gold |

### Risk-Adjusted Metrics

| Metric | Gold | EGX30 |
|--------|------|-------|
| Sharpe Ratio | 0.788 | 0.450 |
| Sortino Ratio | 0.85 | 0.52 |
| Calmar Ratio | 1.66 | 0.49 |
| Volatility (Annual) | 29.5% | 20.1% |
| Max Drawdown | -19.8% | -38.6% |

### Portfolio Optimization Results

| Portfolio | Gold Weight | EGX30 Weight | Sharpe Ratio |
|-----------|-------------|--------------|--------------|
| Gold Only | 100% | 0% | 0.788 |
| EGX30 Only | 0% | 100% | 0.450 |
| **Optimal** | **58.2%** | **41.8%** | **0.868** |

**Improvement**: +10.2% over Gold alone, +92.9% over EGX30 alone

## 🔮 Future Enhancements

- [ ] **Real-time data streaming** - Live price updates via yfinance
- [ ] **Machine Learning integration** - Predict which asset will outperform
- [ ] **Scenario analysis** - User-defined devaluation simulations
- [ ] **Export functionality** - Download charts and data as PNG/CSV
- [ ] **Multi-language support** - English/Arabic interface
- [ ] **Mobile-responsive design** - Optimized for smartphones
- [ ] **Sentiment analysis** - News impact on gold/EGX30 performance
- [ ] **Rolling correlations** - Time-varying diversification benefits

## ⚠️ Limitations

1. **No dividends** — EGX30 total return index would be higher when dividends are included
2. **Official exchange rate only** — Parallel (black market) rate may better reflect actual investor behavior
3. **Global confounding** — USD gold price is influenced by global factors independent of EGP devaluation
4. **No transaction costs** — Real trading incurs brokerage fees, bid-ask spreads, and potential liquidity constraints
5. **No tax treatment** — Capital gains tax rules differ between gold and equities in Egypt
6. **Historical data** — Past performance does not guarantee future results

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

Distributed under the MIT License. See `LICENSE` for more information.

## 📧 Contact

**Lujain Hesham** - [GitHub](https://github.com/LujainHesham)

Project Link: [https://github.com/LujainHesham/GoldVsEGX30](https://github.com/LujainHesham/GoldVsEGX30)

Live Demo: [https://goldvsegx30-ezrziurlddmhmsy6eoyi2a.streamlit.app/](https://goldvsegx30-ezrziurlddmhmsy6eoyi2a.streamlit.app/)

## 🙏 Acknowledgments

- **yfinance** - Free financial data API
- **Plotly** - Interactive visualization library
- **Streamlit** - Web application framework
- **Central Bank of Egypt (CBE)** - Exchange rate policy data
- **Investing.com** - EGX30 historical data

## 📚 References

1. Central Bank of Egypt - Monetary Policy Reports (2020-2026)
2. International Monetary Fund - Egypt Country Reports
3. "Gold as a Hedge Against Currency Devaluation" - World Gold Council
4. Markowitz, H. (1952) - Portfolio Selection
5. Sharpe, W.F. (1966) - Mutual Fund Performance

---

## 🚀 Quick Links

| Link | Purpose |
|------|---------|
| [Live Dashboard](https://goldvsegx30-ezrziurlddmhmsy6eoyi2a.streamlit.app/) | Interactive web application |
| [GitHub Repository](https://github.com/LujainHesham/GoldVsEGX30) | Source code and documentation |
| [Requirements.txt](https://github.com/LujainHesham/GoldVsEGX30/blob/main/requirements.txt) | Python dependencies |

---

⭐ Star this repository if you found it useful for understanding asset performance during currency crises!
