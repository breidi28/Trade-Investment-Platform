# Investment Dashboard

A Flask-based investment tracking dashboard for monitoring stock and forex trades.

## Features

- **Statistics Page**: Comprehensive table showing all trade details including:
  - Market (EUR/USD, GBP/USD, D30EUR, etc.)
  - Date and Time
  - Session (London/New York)
  - Setup details
  - Order type (Buy/Sell)
  - Liquidity and MSS status
  - Results (Win/Loss/Break Even)
  - Reentry tracking
  - FVG and SL points
  - Profit in USD and percentage
  - Setup photo support

- **Summary Cards**: Quick overview of:
  - Total trades
  - Win/Loss/Break Even counts
  - Total profit
  - Win rate percentage

- **Add Trade Form**: Easy-to-use form for adding new trades

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open your browser and navigate to:
```
http://localhost:5000
```

## Project Structure

```
invest/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── templates/
│   ├── statistics.html   # Statistics page with trade table
│   └── add_trade.html    # Form to add new trades
└── static/
    └── css/
        └── style.css     # Dashboard styling
```

## Usage

- Navigate to the **Statistics** page to view all trades and summary statistics
- Click **Add Trade** to record a new trade
- All data is currently stored in memory (will be lost on restart)

## Future Enhancements

- Database integration for persistent storage
- Additional pages (analytics, charts, reports)
- Photo upload functionality
- Trade editing and deletion
- Export functionality (CSV/PDF)
- Advanced filtering and search
