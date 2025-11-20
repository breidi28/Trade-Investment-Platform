# Investment Dashboard

A comprehensive Flask-based trading dashboard for monitoring and analyzing stock and forex trades with interactive charts and detailed analytics.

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
- **Statistics Table**: Complete trade history with:
  - Market, date, time, session
  - Setup details and order type
  - Liquidity and MSS status
  - Results and reentry tracking
  - Profit metrics (USD and %)
- **Edit/Delete**: Manage existing trades
- **Settings**: Configure initial capital

## Quick Start (Windows)

### For First-Time Setup:
1. **Install Python** (if not already installed):
   - Download Python 3.7+ from [python.org](https://www.python.org/downloads/)
   - During installation, **check "Add Python to PATH"**
   
2. **Run Setup**:
   - Double-click `setup.bat`
   - The script will automatically:
     - Check Python installation
     - Create virtual environment
     - Install all dependencies

### To Run the Dashboard:
1. Double-click `run.bat`
2. Open browser to `http://127.0.0.1:5000`
3. Press `Ctrl+C` in the terminal to stop

## Manual Installation

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Setup Steps

1. Create a virtual environment:
```bash
python -m venv .venv
```

2. Activate the virtual environment:
```bash
# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser to:
```
http://127.0.0.1:5000
```

## Project Structure

```
invest/
├── app.py                      # Main Flask application with routes
├── requirements.txt            # Python dependencies
├── setup.bat                   # Automated setup script (Windows)
├── run.bat                     # Quick launch script (Windows)
├── trades.db                   # SQLite database
├── templates/
│   ├── base.html              # Base template with navigation
│   ├── dashboard.html         # Main dashboard with statistics
│   ├── market_charts.html     # Interactive Plotly charts
│   ├── detailed_market.html   # Market-specific analysis
│   ├── statistics.html        # Complete trade history table
│   ├── add_trade.html         # Trade entry form
│   ├── edit_trade.html        # Trade editing form
│   └── settings.html          # Application settings
└── static/
    └── css/
        └── style.css          # Custom dark theme styling
```

## Technologies Used

- **Backend**: Flask 3.0.0, SQLAlchemy
- **Database**: SQLite
- **Frontend**: Bootstrap 5.3.2, Plotly 5.18.0
- **Theme**: Custom dark mode (#1a1b1e background)

## Usage Guide

### Navigation
- **Dashboard**: Overview with win rates and time filtering
- **Statistics**: Full trade history table with edit/delete options
- **Market Charts**: Interactive visualizations with time ranges
- **Detailed Market**: Market-specific deep dive analysis
- **Add Trade**: Record new trades
- **Settings**: Configure initial capital

### Time Range Filtering
Available on Dashboard, Charts, and Detailed Market pages:
- **1D**: Last 24 hours
- **1W**: Last 7 days
- **1M**: Last 30 days
- **3M**: Last 90 days (quarter)
- **1Y**: Last 365 days
- **ALL**: All recorded trades

### Data Persistence
- All trades stored in SQLite database (`trades.db`)
- Data persists between sessions
- Initial capital configurable in Settings

## Sharing with Others

To share this dashboard:

1. Copy the entire `invest` folder
2. Share with friends/colleagues
3. They run `setup.bat` once
4. Then use `run.bat` to launch

**Note**: Make sure to include the `trades.db` file if you want to share your trade data, or exclude it for a fresh installation.
