# Investment Dashboard

A comprehensive Flask-based trading dashboard for monitoring and analyzing stock and forex trades with interactive charts, detailed analytics, and AI-powered insights.

![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![Flask](https://img.shields.io/badge/flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

### 📊 Dashboard Overview
- **Summary Statistics**: Total trades, wins, losses, break evens, total profit, win rate, and current capital
- **Win Rate Analytics**: Detailed win rates by:
  - Market (EUR/USD, GBP/USD, D30EUR, etc.)
  - Session (London, New York, Asian, Sydney)
  - Setup type
  - Liquidity conditions
  - Order type (Buy/Sell)
  - MSS status
- **Time Range Filtering**: View statistics for 1 Day, 1 Week, 1 Month, 3 Months, 1 Year, or All Time
- **Recent Trades Table**: Quick view of latest trading activity

### 📈 Interactive Charts (Plotly)
- **Multiple Metrics**:
  - Profit in USD
  - Profit percentage
  - Cumulative profit tracking
- **Time Range Selection**: Google-style buttons (1D, 1W, 1M, 3M, 1Y, ALL)
- **Color-Coded Data Points**: 
  - Green for wins
  - Red for losses
  - Yellow for break evens
- **Dark Theme**: Professional dark mode interface

### 🎯 Detailed Market Analysis
- Filter by specific market
- Choose calculation method (All/Win/Loss)
- Time range filtering
- Market-specific statistics:
  - Total trades
  - Win/Loss/Break Even counts
  - Win rate percentage
  - Average profit per trade
  - Cumulative profit percentage

### 📝 Trade Management
- **Add Trades**: Comprehensive form with all trading parameters
- **Trade History**: Complete searchable/filterable trade log
- **Edit/Delete**: Manage existing trades
- **CSV/PDF Export**: Download your trading data
- **Settings**: Configure initial capital and backups

### 🤖 AI Insights (Machine Learning)
- **Win Probability Predictor**: ML model predicts success chance before you trade
- **Feature Importance Analysis**: Shows which factors (Market, Session, Setup) matter most
- **Best Conditions**: Identifies your highest win-rate combinations
- **Random Forest Classifier**: Trained on your historical data

### 📊 Advanced Statistics
- **Expectancy**: Average profit per trade
- **System Quality Number (SQN)**: Professional system scoring
- **Kelly Criterion**: Optimal position sizing recommendation
- **Profit Factor**: Risk/reward ratio analysis
- **Win/Loss Breakdown**: Detailed performance metrics

### 📅 Calendar View
- **Monthly Heat Map**: Visual profit/loss calendar
- **Daily Trade Count**: Quick overview of trading activity
- **Click-to-View**: See trades for any specific date

## Quick Start

### Windows Users

1. **Install Python 3.7+** from [python.org](https://www.python.org/downloads/)
   - ⚠️ **Important**: Check "Add Python to PATH" during installation
   
2. **Download/Clone this repository**:
   ```bash
   git clone https://github.com/yourusername/invest.git
   cd invest
   ```

3. **Run Setup** (first time only):
   - Double-click `setup.bat`
   - Wait for all dependencies to install

4. **Launch the Dashboard**:
   - Double-click `run.bat`
   - Open browser to `http://127.0.0.1:5000`
   - Press `Ctrl+C` in terminal to stop

### Linux/Mac Users

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/invest.git
   cd invest
   ```

2. **Create virtual environment**:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # Mac/Linux
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   python app.py
   ```

5. **Open your browser** to `http://127.0.0.1:5000`

## Project Structure

```
invest/
├── app.py                      # Main Flask application
├── ml_analysis.py              # Machine learning models
├── migrate_db.py               # Database migration script
├── requirements.txt            # Python dependencies
├── setup.bat                   # Windows setup script
├── run.bat                     # Windows launcher
├── .gitignore                  # Git ignore rules
├── instance/
│   └── trades.db              # SQLite database (auto-created)
├── templates/
│   ├── dashboard.html         # Main dashboard
│   ├── performance_charts.html # Performance analytics
│   ├── statistics.html        # Advanced metrics
│   ├── ai_insights.html       # ML predictions
│   ├── calendar.html          # Calendar heatmap
│   ├── trade_history.html     # Trade log with filters
│   ├── add_trade.html         # Trade entry form
│   ├── edit_trade.html        # Trade editor
│   ├── detailed_market.html   # Market analysis
│   ├── market_charts.html     # Market-specific charts
│   └── settings.html          # App configuration
└── static/
    ├── css/
    │   └── style.css          # Custom dark theme
    └── js/
        └── main.js            # Frontend JavaScript
```

## Technologies Used

- **Backend**: Flask 3.0.0, SQLAlchemy 2.0.44
- **Database**: SQLite
- **Machine Learning**: scikit-learn 1.3.2, pandas 2.1.4, numpy 1.26.2
- **Visualization**: Plotly 5.18.0, Chart.js
- **Reports**: ReportLab 4.0.7 (PDF generation)
- **Frontend**: Bootstrap 5.3.2, Bootstrap Icons
- **Theme**: Custom dark mode with flat design

## Requirements

- Python 3.7 or higher
- pip (usually comes with Python)
- Internet connection (for initial setup only)

All Python packages are listed in `requirements.txt` and installed automatically.

## Troubleshooting

### "Python is not recognized"
- Make sure Python is installed and added to PATH
- Restart your terminal/command prompt after installing Python

### "ModuleNotFoundError"
- Run `setup.bat` again to install missing dependencies
- Or manually: `pip install -r requirements.txt`

### Database errors
- Delete `instance/trades.db` and restart the app (creates fresh database)
- Or run `python migrate_db.py` to update the schema

### Port already in use
- Close any other Flask applications
- Or change the port in `app.py`: `app.run(debug=True, host='0.0.0.0', port=5001)`

## Data Privacy

- All data is stored **locally** in SQLite database
- No external servers or cloud services
- Your trading data stays on your computer
- Safe to use with real trading data

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests

## License

This project is open source and available under the MIT License.
