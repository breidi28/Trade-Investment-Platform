from flask import Flask, render_template, request, redirect, url_for, send_file, Response, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os
import csv
import io
import sqlite3
import shutil
from ml_analysis import TradeAnalyzer

app = Flask(__name__)

# Database configuration - uses instance folder for better data organization
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'instance', 'trades.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Ensure instance folder exists
instance_path = os.path.join(basedir, 'instance')
if not os.path.exists(instance_path):
    os.makedirs(instance_path)

db = SQLAlchemy(app)

# Trade Model
class Trade(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    market = db.Column(db.String(50), nullable=False)
    date = db.Column(db.String(20), nullable=False)
    time = db.Column(db.String(10), nullable=False)
    session = db.Column(db.String(20), nullable=False)
    setup = db.Column(db.String(100), nullable=False)
    order = db.Column(db.String(10), nullable=False)
    liquidity = db.Column(db.String(50), nullable=False)
    mss = db.Column(db.String(50), nullable=False)
    result = db.Column(db.String(20), nullable=False)
    reentry = db.Column(db.Boolean, default=False)
    fvg_points = db.Column(db.Float, nullable=False)
    sl_points = db.Column(db.Float, nullable=False)
    profit_usd = db.Column(db.Float, nullable=False)
    profit_pct = db.Column(db.Float, nullable=False)
    setup_photo = db.Column(db.String(500))
    notes = db.Column(db.Text, default='')
    tags = db.Column(db.String(200), default='')  # Comma-separated tags
    
    def __repr__(self):
        return f'<Trade {self.id}: {self.market} - {self.result}>'
    
    def get_tags_list(self):
        """Return tags as a list"""
        if self.tags:
            return [tag.strip() for tag in self.tags.split(',') if tag.strip()]
        return []

# Settings Model
class Settings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    initial_capital = db.Column(db.Float, default=0.0)
    
    def __repr__(self):
        return f'<Settings {self.id}: Initial Capital ${self.initial_capital}>'

# Create database tables
with app.app_context():
    db.create_all()
    # Create default settings if not exists
    if not Settings.query.first():
        default_settings = Settings(initial_capital=0.0)
        db.session.add(default_settings)
        db.session.commit()

@app.route('/')
def index():
    """Dashboard home page with summary statistics"""
    # Get time range parameter
    time_range = request.args.get('time_range', 'all')
    
    # Get all trades from database
    all_trades = Trade.query.all()
    
    # Filter trades by time range and calculate date boundaries
    now = datetime.now()
    cutoff_date = None
    prev_cutoff_date = None
    date_from_str = None
    date_to_str = now.strftime('%b %d, %Y')
    
    if time_range == 'day':
        cutoff_date = now - timedelta(days=1)
        prev_cutoff_date = now - timedelta(days=2)
        date_from_str = cutoff_date.strftime('%b %d, %Y')
    elif time_range == 'week':
        cutoff_date = now - timedelta(weeks=1)
        prev_cutoff_date = now - timedelta(weeks=2)
        date_from_str = cutoff_date.strftime('%b %d, %Y')
    elif time_range == 'month':
        cutoff_date = now - timedelta(days=30)
        prev_cutoff_date = now - timedelta(days=60)
        date_from_str = cutoff_date.strftime('%b %d, %Y')
    elif time_range == 'quarter':
        cutoff_date = now - timedelta(days=90)
        prev_cutoff_date = now - timedelta(days=180)
        date_from_str = cutoff_date.strftime('%b %d, %Y')
    elif time_range == 'year':
        cutoff_date = now - timedelta(days=365)
        prev_cutoff_date = now - timedelta(days=730)
        date_from_str = cutoff_date.strftime('%b %d, %Y')
    
    # Filter current period trades
    if cutoff_date:
        trades = []
        prev_trades = []
        for trade in all_trades:
            try:
                # Parse DD/MM/YYYY format
                trade_date = datetime.strptime(trade.date, '%d/%m/%Y')
                if trade_date >= cutoff_date:
                    trades.append(trade)
                elif trade_date >= prev_cutoff_date:
                    prev_trades.append(trade)
            except ValueError:
                continue
    else:
        trades = all_trades
        prev_trades = []
        if trades:
            # Calculate date range for "all" option
            dates = []
            for t in trades:
                try:
                    dates.append(datetime.strptime(t.date, '%d/%m/%Y'))
                except:
                    pass
            if dates:
                date_from_str = min(dates).strftime('%b %d, %Y')
    
    # Get settings for initial capital
    app_settings = Settings.query.first()
    initial_capital = app_settings.initial_capital if app_settings else 0
    
    # Calculate summary statistics
    total_trades = len(trades)
    wins = sum(1 for t in trades if t.result == 'Win')
    losses = sum(1 for t in trades if t.result == 'Loss')
    break_evens = sum(1 for t in trades if t.result == 'Break Even')
    
    total_profit = sum(t.profit_usd for t in trades)
    current_capital = initial_capital + total_profit
    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
    
    # Calculate risk management metrics
    win_trades = [t for t in trades if t.result == 'Win']
    loss_trades = [t for t in trades if t.result == 'Loss']
    
    avg_win = sum(t.profit_usd for t in win_trades) / len(win_trades) if win_trades else 0
    avg_loss = sum(t.profit_usd for t in loss_trades) / len(loss_trades) if loss_trades else 0
    
    # Profit factor (gross profit / gross loss)
    gross_profit = sum(t.profit_usd for t in win_trades)
    gross_loss = abs(sum(t.profit_usd for t in loss_trades))
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
    
    # Max drawdown calculation
    cumulative = 0
    peak = 0
    max_drawdown = 0
    for trade in trades:
        cumulative += trade.profit_usd
        if cumulative > peak:
            peak = cumulative
        drawdown = peak - cumulative
        if drawdown > max_drawdown:
            max_drawdown = drawdown
    
    # Consecutive wins/losses streaks
    current_streak = 0
    max_win_streak = 0
    max_loss_streak = 0
    prev_result = None
    
    for trade in trades:
        if trade.result == prev_result:
            current_streak += 1
        else:
            if prev_result == 'Win':
                max_win_streak = max(max_win_streak, current_streak)
            elif prev_result == 'Loss':
                max_loss_streak = max(max_loss_streak, current_streak)
            current_streak = 1
            prev_result = trade.result
    
    # Final check for streak
    if prev_result == 'Win':
        max_win_streak = max(max_win_streak, current_streak)
    elif prev_result == 'Loss':
        max_loss_streak = max(max_loss_streak, current_streak)
    
    # Calculate previous period stats for trends
    prev_total_trades = len(prev_trades)
    prev_wins = sum(1 for t in prev_trades if t.result == 'Win')
    prev_total_profit = sum(t.profit_usd for t in prev_trades)
    prev_win_rate = (prev_wins / prev_total_trades * 100) if prev_total_trades > 0 else 0
    
    # Calculate trends (percentage change)
    trades_trend = ((total_trades - prev_total_trades) / prev_total_trades * 100) if prev_total_trades > 0 else 0
    wins_trend = ((wins - prev_wins) / prev_wins * 100) if prev_wins > 0 else 0
    profit_trend = ((total_profit - prev_total_profit) / abs(prev_total_profit) * 100) if prev_total_profit != 0 else 0
    win_rate_trend = win_rate - prev_win_rate
    
    # Calculate today's stats for sticky bar
    today = now.strftime('%d/%m/%Y')
    today_trades = [t for t in all_trades if t.date == today]
    today_profit = sum(t.profit_usd for t in today_trades)
    today_wins = sum(1 for t in today_trades if t.result == 'Win')
    today_win_rate = (today_wins / len(today_trades) * 100) if today_trades else 0
    
    stats = {
        'total_trades': total_trades,
        'wins': wins,
        'losses': losses,
        'break_evens': break_evens,
        'total_profit': total_profit,
        'win_rate': win_rate,
        'current_capital': current_capital,
        'avg_win': avg_win,
        'avg_loss': avg_loss,
        'profit_factor': profit_factor,
        'max_drawdown': max_drawdown,
        'max_win_streak': max_win_streak,
        'max_loss_streak': max_loss_streak,
        'trades_trend': trades_trend,
        'wins_trend': wins_trend,
        'profit_trend': profit_trend,
        'win_rate_trend': win_rate_trend,
        'today_profit': today_profit,
        'today_trades': len(today_trades),
        'today_win_rate': today_win_rate
    }
    
    # Calculate setup win rates
    setup_stats = {}
    for trade in trades:
        setup = trade.setup
        if setup not in setup_stats:
            setup_stats[setup] = {'total': 0, 'wins': 0, 'losses': 0}
        setup_stats[setup]['total'] += 1
        if trade.result == 'Win':
            setup_stats[setup]['wins'] += 1
        elif trade.result == 'Loss':
            setup_stats[setup]['losses'] += 1
    
    # Calculate win rates for each setup
    setup_win_rates = []
    for setup, data in setup_stats.items():
        win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
        setup_win_rates.append({
            'name': setup,
            'total': data['total'],
            'wins': data['wins'],
            'losses': data['losses'],
            'win_rate': win_rate
        })
    setup_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
    
    # Calculate liquidity win rates
    liquidity_stats = {}
    for trade in trades:
        liquidity = trade.liquidity
        if liquidity not in liquidity_stats:
            liquidity_stats[liquidity] = {'total': 0, 'wins': 0, 'losses': 0}
        liquidity_stats[liquidity]['total'] += 1
        if trade.result == 'Win':
            liquidity_stats[liquidity]['wins'] += 1
        elif trade.result == 'Loss':
            liquidity_stats[liquidity]['losses'] += 1
    
    # Calculate win rates for each liquidity
    liquidity_win_rates = []
    for liquidity, data in liquidity_stats.items():
        win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
        liquidity_win_rates.append({
            'name': liquidity,
            'total': data['total'],
            'wins': data['wins'],
            'losses': data['losses'],
            'win_rate': win_rate
        })
    liquidity_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
    
    # Calculate market win rates
    market_stats = {}
    for trade in trades:
        market = trade.market
        if market not in market_stats:
            market_stats[market] = {'total': 0, 'wins': 0, 'losses': 0}
        market_stats[market]['total'] += 1
        if trade.result == 'Win':
            market_stats[market]['wins'] += 1
        elif trade.result == 'Loss':
            market_stats[market]['losses'] += 1
    
    # Calculate win rates for each market
    market_win_rates = []
    for market, data in market_stats.items():
        win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
        market_win_rates.append({
            'name': market,
            'total': data['total'],
            'wins': data['wins'],
            'losses': data['losses'],
            'win_rate': win_rate
        })
    market_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
    
    # Calculate order win rates
    order_stats = {}
    for trade in trades:
        order = trade.order
        if order not in order_stats:
            order_stats[order] = {'total': 0, 'wins': 0, 'losses': 0}
        order_stats[order]['total'] += 1
        if trade.result == 'Win':
            order_stats[order]['wins'] += 1
        elif trade.result == 'Loss':
            order_stats[order]['losses'] += 1
    
    # Calculate win rates for each order
    order_win_rates = []
    for order, data in order_stats.items():
        win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
        order_win_rates.append({
            'name': order,
            'total': data['total'],
            'wins': data['wins'],
            'losses': data['losses'],
            'win_rate': win_rate
        })
    order_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
    
    # Calculate MSS win rates
    mss_stats = {}
    for trade in trades:
        mss = trade.mss
        if mss not in mss_stats:
            mss_stats[mss] = {'total': 0, 'wins': 0, 'losses': 0}
        mss_stats[mss]['total'] += 1
        if trade.result == 'Win':
            mss_stats[mss]['wins'] += 1
        elif trade.result == 'Loss':
            mss_stats[mss]['losses'] += 1
    
    # Calculate win rates for each MSS
    mss_win_rates = []
    for mss, data in mss_stats.items():
        win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
        mss_win_rates.append({
            'name': mss,
            'total': data['total'],
            'wins': data['wins'],
            'losses': data['losses'],
            'win_rate': win_rate
        })
    mss_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
    
    # Calculate session win rates
    session_stats = {}
    for trade in trades:
        session = trade.session
        if session not in session_stats:
            session_stats[session] = {'total': 0, 'wins': 0, 'losses': 0}
        session_stats[session]['total'] += 1
        if trade.result == 'Win':
            session_stats[session]['wins'] += 1
        elif trade.result == 'Loss':
            session_stats[session]['losses'] += 1
    
    # Calculate win rates for each session
    session_win_rates = []
    for session, data in session_stats.items():
        win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
        session_win_rates.append({
            'name': session,
            'total': data['total'],
            'wins': data['wins'],
            'losses': data['losses'],
            'win_rate': win_rate
        })
    session_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
    
    return render_template('dashboard.html', stats=stats, setup_win_rates=setup_win_rates, 
                         liquidity_win_rates=liquidity_win_rates, market_win_rates=market_win_rates,
                         order_win_rates=order_win_rates, mss_win_rates=mss_win_rates,
                         session_win_rates=session_win_rates, time_range=time_range,
                         date_from=date_from_str, date_to=date_to_str)

@app.route('/detailed-market', methods=['GET'])
def detailed_market():
    """Display detailed market analysis page"""
    from datetime import datetime, timedelta
    
    # Get all trades
    trades = Trade.query.all()
    
    # Get selected market from query parameter
    selected_market = request.args.get('market', '')
    
    # Get calculation method (average or median)
    calc_method = request.args.get('calc_method', 'average')
    
    # Get time range parameter
    time_range = request.args.get('time_range', 'all')
    
    # Get unique markets for dropdown
    markets = sorted(list(set(trade.market for trade in trades)))
    
    # Initialize stats
    stats = None
    setup_win_rates = []
    liquidity_win_rates = []
    order_win_rates = []
    mss_win_rates = []
    recent_trades = []
    
    if selected_market:
        # Filter trades by selected market
        market_trades = [t for t in trades if t.market == selected_market]
        
        # Filter by time range if not 'all'
        if time_range != 'all':
            cutoff_date = datetime.now()
            if time_range == 'day':
                cutoff_date -= timedelta(days=1)
            elif time_range == 'week':
                cutoff_date -= timedelta(weeks=1)
            elif time_range == 'month':
                cutoff_date -= timedelta(days=30)
            elif time_range == 'quarter':
                cutoff_date -= timedelta(days=90)
            elif time_range == 'year':
                cutoff_date -= timedelta(days=365)
            
            # Filter trades by date
            filtered_trades = []
            for trade in market_trades:
                # Parse DD/MM/YYYY format
                date_parts = trade.date.split('/')
                if len(date_parts) == 3:
                    trade_date = datetime(
                        int(date_parts[2]),  # year
                        int(date_parts[1]),  # month
                        int(date_parts[0])   # day
                    )
                    if trade_date >= cutoff_date:
                        filtered_trades.append(trade)
            
            market_trades = filtered_trades
        
        # Calculate summary statistics
        total_trades = len(market_trades)
        wins = sum(1 for t in market_trades if t.result == 'Win')
        losses = sum(1 for t in market_trades if t.result == 'Loss')
        break_evens = sum(1 for t in market_trades if t.result == 'Break Even')
        
        total_profit = sum(t.profit_usd for t in market_trades)
        win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
        
        # Calculate profit percentage based on method
        if calc_method == 'median':
            profit_pcts = sorted([t.profit_pct for t in market_trades])
            if len(profit_pcts) > 0:
                mid = len(profit_pcts) // 2
                if len(profit_pcts) % 2 == 0:
                    avg_profit_pct = (profit_pcts[mid - 1] + profit_pcts[mid]) / 2
                else:
                    avg_profit_pct = profit_pcts[mid]
            else:
                avg_profit_pct = 0
        else:  # average
            avg_profit_pct = (sum(t.profit_pct for t in market_trades) / total_trades) if total_trades > 0 else 0
        
        # Calculate cumulative profit percentage
        cumulative_profit_pct = sum(t.profit_pct for t in market_trades)
        
        stats = {
            'total_trades': total_trades,
            'wins': wins,
            'losses': losses,
            'break_evens': break_evens,
            'total_profit': total_profit,
            'avg_profit_pct': avg_profit_pct,
            'cumulative_profit_pct': cumulative_profit_pct,
            'win_rate': win_rate
        }
        
        # Calculate setup win rates
        setup_stats = {}
        for trade in market_trades:
            setup = trade.setup
            if setup not in setup_stats:
                setup_stats[setup] = {'total': 0, 'wins': 0, 'losses': 0}
            setup_stats[setup]['total'] += 1
            if trade.result == 'Win':
                setup_stats[setup]['wins'] += 1
            elif trade.result == 'Loss':
                setup_stats[setup]['losses'] += 1
        
        for setup, data in setup_stats.items():
            win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
            setup_win_rates.append({
                'name': setup,
                'total': data['total'],
                'wins': data['wins'],
                'losses': data['losses'],
                'win_rate': win_rate
            })
        setup_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
        
        # Calculate liquidity win rates
        liquidity_stats = {}
        for trade in market_trades:
            liquidity = trade.liquidity
            if liquidity not in liquidity_stats:
                liquidity_stats[liquidity] = {'total': 0, 'wins': 0, 'losses': 0}
            liquidity_stats[liquidity]['total'] += 1
            if trade.result == 'Win':
                liquidity_stats[liquidity]['wins'] += 1
            elif trade.result == 'Loss':
                liquidity_stats[liquidity]['losses'] += 1
        
        for liquidity, data in liquidity_stats.items():
            win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
            liquidity_win_rates.append({
                'name': liquidity,
                'total': data['total'],
                'wins': data['wins'],
                'losses': data['losses'],
                'win_rate': win_rate
            })
        liquidity_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
        
        # Calculate order win rates
        order_stats = {}
        for trade in market_trades:
            order = trade.order
            if order not in order_stats:
                order_stats[order] = {'total': 0, 'wins': 0, 'losses': 0}
            order_stats[order]['total'] += 1
            if trade.result == 'Win':
                order_stats[order]['wins'] += 1
            elif trade.result == 'Loss':
                order_stats[order]['losses'] += 1
        
        for order, data in order_stats.items():
            win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
            order_win_rates.append({
                'name': order,
                'total': data['total'],
                'wins': data['wins'],
                'losses': data['losses'],
                'win_rate': win_rate
            })
        order_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
        
        # Calculate MSS win rates
        mss_stats = {}
        for trade in market_trades:
            mss = trade.mss
            if mss not in mss_stats:
                mss_stats[mss] = {'total': 0, 'wins': 0, 'losses': 0}
            mss_stats[mss]['total'] += 1
            if trade.result == 'Win':
                mss_stats[mss]['wins'] += 1
            elif trade.result == 'Loss':
                mss_stats[mss]['losses'] += 1
        
        for mss, data in mss_stats.items():
            win_rate = (data['wins'] / data['total'] * 100) if data['total'] > 0 else 0
            mss_win_rates.append({
                'name': mss,
                'total': data['total'],
                'wins': data['wins'],
                'losses': data['losses'],
                'win_rate': win_rate
            })
        mss_win_rates.sort(key=lambda x: x['win_rate'], reverse=True)
        
        # Get recent trades for this market
        recent_trades = Trade.query.filter_by(market=selected_market).order_by(Trade.id.desc()).limit(10).all()
    
    return render_template('detailed_market.html', 
                         markets=markets,
                         selected_market=selected_market,
                         calc_method=calc_method,
                         time_range=time_range,
                         stats=stats,
                         setup_win_rates=setup_win_rates,
                         liquidity_win_rates=liquidity_win_rates,
                         order_win_rates=order_win_rates,
                         mss_win_rates=mss_win_rates,
                         recent_trades=recent_trades)

@app.route('/trade-history')
def trade_history():
    """Display trade history page with all trades and filters"""
    # Get filter parameters
    search_query = request.args.get('search', '').strip()
    market_filter = request.args.get('market', '')
    result_filter = request.args.get('result', '')
    setup_filter = request.args.get('setup', '')
    date_from = request.args.get('date_from', '')
    date_to = request.args.get('date_to', '')
    
    # Start with all trades
    query = Trade.query
    
    # Apply filters
    if search_query:
        query = query.filter(
            db.or_(
                Trade.market.contains(search_query),
                Trade.setup.contains(search_query),
                Trade.notes.contains(search_query)
            )
        )
    
    if market_filter:
        query = query.filter(Trade.market == market_filter)
    
    if result_filter:
        query = query.filter(Trade.result == result_filter)
    
    if setup_filter:
        query = query.filter(Trade.setup == setup_filter)
    
    if date_from:
        # Convert YYYY-MM-DD to DD/MM/YYYY for comparison
        try:
            date_obj = datetime.strptime(date_from, '%Y-%m-%d')
            for trade in Trade.query.all():
                try:
                    trade_date = datetime.strptime(trade.date, '%d/%m/%Y')
                    if trade_date < date_obj:
                        query = query.filter(Trade.id != trade.id)
                except ValueError:
                    continue
        except ValueError:
            pass
    
    if date_to:
        # Convert YYYY-MM-DD to DD/MM/YYYY for comparison
        try:
            date_obj = datetime.strptime(date_to, '%Y-%m-%d')
            for trade in Trade.query.all():
                try:
                    trade_date = datetime.strptime(trade.date, '%d/%m/%Y')
                    if trade_date > date_obj:
                        query = query.filter(Trade.id != trade.id)
                except ValueError:
                    continue
        except ValueError:
            pass
    
    # Get filtered trades
    trades = query.order_by(Trade.id.desc()).all()
    
    # Get unique values for filter dropdowns
    all_trades = Trade.query.all()
    markets = sorted(list(set(t.market for t in all_trades)))
    setups = sorted(list(set(t.setup for t in all_trades)))
    results = ['Win', 'Loss', 'Break Even']
    
    return render_template('trade_history.html', 
                         trades=trades,
                         markets=markets,
                         setups=setups,
                         results=results,
                         filters={
                             'search': search_query,
                             'market': market_filter,
                             'result': result_filter,
                             'setup': setup_filter,
                             'date_from': date_from,
                             'date_to': date_to
                         })

@app.route('/edit_trade/<int:trade_id>', methods=['GET', 'POST'])
def edit_trade(trade_id):
    """Edit an existing trade"""
    trade = Trade.query.get_or_404(trade_id)
    
    if request.method == 'POST':
        # Convert date from YYYY-MM-DD to DD/MM/YYYY
        date_input = request.form.get('date')
        if date_input:
            date_parts = date_input.split('-')
            formatted_date = f"{date_parts[2]}/{date_parts[1]}/{date_parts[0]}"
        else:
            formatted_date = trade.date
        
        # Handle market selection
        market_value = request.form.get('market')
        if market_value == 'custom':
            market_value = request.form.get('market-custom', '')
        
        # Handle setup selection
        setup_value = request.form.get('setup')
        if setup_value == 'custom':
            setup_value = request.form.get('setup-custom', '')
        
        # Handle liquidity selection
        liquidity_value = request.form.get('liquidity')
        if liquidity_value == 'custom':
            liquidity_value = request.form.get('liquidity-custom', '')
        
        # Update trade
        trade.market = market_value
        trade.date = formatted_date
        trade.time = request.form.get('time')
        trade.session = request.form.get('session')
        trade.setup = setup_value
        trade.order = request.form.get('order')
        trade.liquidity = liquidity_value
        trade.mss = request.form.get('mss')
        trade.result = request.form.get('result')
        trade.reentry = request.form.get('reentry') == 'on'
        trade.fvg_points = float(request.form.get('fvg_points', 0))
        trade.sl_points = float(request.form.get('sl_points', 0))
        trade.profit_usd = float(request.form.get('profit_usd', 0))
        trade.profit_pct = float(request.form.get('profit_pct', 0))
        trade.setup_photo = request.form.get('setup_photo') or None
        trade.notes = request.form.get('notes', '')
        trade.tags = request.form.get('tags', '')
        
        db.session.commit()
        flash('Trade updated successfully!', 'success')
        return redirect(url_for('trade_history'))
    
    # Convert date from DD/MM/YYYY to YYYY-MM-DD for the date input
    date_parts = trade.date.split('/')
    formatted_date = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}" if len(date_parts) == 3 else ''
    
    return render_template('edit_trade.html', trade=trade, formatted_date=formatted_date)

@app.route('/delete_trade/<int:trade_id>')
def delete_trade(trade_id):
    """Delete a trade"""
    trade = Trade.query.get_or_404(trade_id)
    db.session.delete(trade)
    db.session.commit()
    flash('Trade deleted successfully!', 'success')
    return redirect(url_for('trade_history'))

@app.route('/add_trade', methods=['GET', 'POST'])
def add_trade():
    """Add a new trade"""
    if request.method == 'POST':
        # Convert date from YYYY-MM-DD to DD/MM/YYYY
        date_input = request.form.get('date')
        if date_input:
            date_parts = date_input.split('-')
            formatted_date = f"{date_parts[2]}/{date_parts[1]}/{date_parts[0]}"
        else:
            formatted_date = ''
        
        # Handle market selection (use custom input if 'custom' is selected)
        market_value = request.form.get('market')
        if market_value == 'custom':
            market_value = request.form.get('market-custom', '')
        
        # Handle setup selection (use custom input if 'custom' is selected)
        setup_value = request.form.get('setup')
        if setup_value == 'custom':
            setup_value = request.form.get('setup-custom', '')
        
        # Handle liquidity selection (use custom input if 'custom' is selected)
        liquidity_value = request.form.get('liquidity')
        if liquidity_value == 'custom':
            liquidity_value = request.form.get('liquidity-custom', '')
        
        new_trade = Trade(
            market=market_value,
            date=formatted_date,
            time=request.form.get('time'),
            session=request.form.get('session'),
            setup=setup_value,
            order=request.form.get('order'),
            liquidity=liquidity_value,
            mss=request.form.get('mss'),
            result=request.form.get('result'),
            reentry=request.form.get('reentry') == 'on',
            fvg_points=float(request.form.get('fvg_points', 0)),
            sl_points=float(request.form.get('sl_points', 0)),
            profit_usd=float(request.form.get('profit_usd', 0)),
            profit_pct=float(request.form.get('profit_pct', 0)),
            setup_photo=request.form.get('setup_photo') or None,
            notes=request.form.get('notes', ''),
            tags=request.form.get('tags', '')
        )
        db.session.add(new_trade)
        db.session.commit()
        flash('Trade added successfully!', 'success')
        return redirect(url_for('trade_history'))
    
    return render_template('add_trade.html')

@app.route('/calendar')
def calendar_view():
    """Display calendar view with daily P&L"""
    from calendar import monthrange
    
    # Get month and year from query params, default to current
    now = datetime.now()
    year = int(request.args.get('year', now.year))
    month = int(request.args.get('month', now.month))
    
    # Get all trades
    all_trades = Trade.query.all()
    
    # Group trades by date and calculate daily P&L
    daily_data = {}
    for trade in all_trades:
        try:
            trade_date = datetime.strptime(trade.date, '%d/%m/%Y')
            date_key = trade_date.strftime('%Y-%m-%d')
            
            if date_key not in daily_data:
                daily_data[date_key] = {
                    'profit': 0,
                    'trades': 0,
                    'wins': 0,
                    'losses': 0
                }
            
            daily_data[date_key]['profit'] += trade.profit_usd
            daily_data[date_key]['trades'] += 1
            if trade.result == 'Win':
                daily_data[date_key]['wins'] += 1
            elif trade.result == 'Loss':
                daily_data[date_key]['losses'] += 1
        except ValueError:
            continue
    
    # Get calendar data for selected month
    first_weekday, num_days = monthrange(year, month)
    
    # Create calendar structure
    calendar_weeks = []
    week = [None] * first_weekday  # Empty cells for days before month starts
    
    for day in range(1, num_days + 1):
        date_key = f"{year}-{month:02d}-{day:02d}"
        day_data = daily_data.get(date_key, {'profit': 0, 'trades': 0, 'wins': 0, 'losses': 0})
        
        week.append({
            'day': day,
            'profit': day_data['profit'],
            'trades': day_data['trades'],
            'wins': day_data['wins'],
            'losses': day_data['losses'],
            'date': date_key
        })
        
        if len(week) == 7:
            calendar_weeks.append(week)
            week = []
    
    # Fill remaining days in last week
    if week:
        while len(week) < 7:
            week.append(None)
        calendar_weeks.append(week)
    
    # Calculate month statistics
    month_start = datetime(year, month, 1)
    if month == 12:
        month_end = datetime(year + 1, 1, 1)
    else:
        month_end = datetime(year, month + 1, 1)
    
    month_trades = []
    for trade in all_trades:
        try:
            trade_date = datetime.strptime(trade.date, '%d/%m/%Y')
            if month_start <= trade_date < month_end:
                month_trades.append(trade)
        except ValueError:
            continue
    
    month_stats = {
        'total_trades': len(month_trades),
        'total_profit': sum(t.profit_usd for t in month_trades),
        'wins': sum(1 for t in month_trades if t.result == 'Win'),
        'losses': sum(1 for t in month_trades if t.result == 'Loss'),
        'win_rate': (sum(1 for t in month_trades if t.result == 'Win') / len(month_trades) * 100) if month_trades else 0
    }
    
    # Get month name
    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    month_name = month_names[month - 1]
    
    # Calculate previous and next month
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1
    
    return render_template('calendar.html',
                         calendar_weeks=calendar_weeks,
                         month=month,
                         month_name=month_name,
                         year=year,
                         month_stats=month_stats,
                         prev_month=prev_month,
                         prev_year=prev_year,
                         next_month=next_month,
                         next_year=next_year)

@app.route('/performance-charts')
def performance_charts():
    """Display performance analytics charts"""
    import plotly.graph_objs as go
    import plotly.io as pio
    
    # Get all trades ordered by date
    all_trades = Trade.query.all()
    
    # Sort trades by date
    sorted_trades = sorted(all_trades, key=lambda x: datetime.strptime(x.date, '%d/%m/%Y'))
    
    if not sorted_trades:
        return render_template('performance_charts.html', charts={})
    
    # Prepare data
    dates = [trade.date for trade in sorted_trades]
    
    # 1. Equity Curve
    cumulative_profit = []
    cumsum = 0
    for trade in sorted_trades:
        cumsum += trade.profit_usd
        cumulative_profit.append(cumsum)
    
    equity_fig = go.Figure()
    equity_fig.add_trace(go.Scatter(
        x=dates,
        y=cumulative_profit,
        mode='lines+markers',
        name='Equity',
        line=dict(color='#2374e1', width=2),
        marker=dict(size=6),
        fill='tozeroy',
        fillcolor='rgba(35, 116, 225, 0.1)'
    ))
    equity_fig.update_layout(
        title='Equity Curve',
        xaxis_title='Date',
        yaxis_title='Cumulative Profit ($)',
        template='plotly_dark',
        paper_bgcolor='#1a1b1e',
        plot_bgcolor='#242526',
        font=dict(color='#e4e6eb'),
        height=400
    )
    
    # 2. Win Rate Trend (rolling 10 trades)
    win_rates = []
    for i in range(len(sorted_trades)):
        start = max(0, i - 9)
        recent_trades = sorted_trades[start:i+1]
        wins = sum(1 for t in recent_trades if t.result == 'Win')
        win_rate = (wins / len(recent_trades)) * 100
        win_rates.append(win_rate)
    
    winrate_fig = go.Figure()
    winrate_fig.add_trace(go.Scatter(
        x=dates,
        y=win_rates,
        mode='lines',
        name='Win Rate',
        line=dict(color='#31d158', width=2)
    ))
    winrate_fig.add_hline(y=50, line_dash="dash", line_color="gray", annotation_text="50%")
    winrate_fig.update_layout(
        title='Win Rate Trend (Rolling 10 Trades)',
        xaxis_title='Date',
        yaxis_title='Win Rate (%)',
        template='plotly_dark',
        paper_bgcolor='#1a1b1e',
        plot_bgcolor='#242526',
        font=dict(color='#e4e6eb'),
        height=400
    )
    
    # 3. Profit Distribution
    profit_values = [trade.profit_usd for trade in sorted_trades]
    
    profit_dist_fig = go.Figure()
    profit_dist_fig.add_trace(go.Histogram(
        x=profit_values,
        nbinsx=30,
        marker=dict(
            color=profit_values,
            colorscale='RdYlGn',
            line=dict(width=1, color='#1a1b1e')
        ),
        name='Profit Distribution'
    ))
    profit_dist_fig.update_layout(
        title='Profit Distribution',
        xaxis_title='Profit ($)',
        yaxis_title='Frequency',
        template='plotly_dark',
        paper_bgcolor='#1a1b1e',
        plot_bgcolor='#242526',
        font=dict(color='#e4e6eb'),
        height=400
    )
    
    # 4. Monthly Performance
    monthly_data = {}
    for trade in sorted_trades:
        try:
            date_obj = datetime.strptime(trade.date, '%d/%m/%Y')
            month_key = date_obj.strftime('%Y-%m')
            if month_key not in monthly_data:
                monthly_data[month_key] = 0
            monthly_data[month_key] += trade.profit_usd
        except ValueError:
            continue
    
    months = sorted(monthly_data.keys())
    monthly_profits = [monthly_data[m] for m in months]
    
    monthly_fig = go.Figure()
    monthly_fig.add_trace(go.Bar(
        x=months,
        y=monthly_profits,
        marker=dict(
            color=monthly_profits,
            colorscale='RdYlGn',
            line=dict(width=1, color='#1a1b1e')
        ),
        name='Monthly Profit'
    ))
    monthly_fig.update_layout(
        title='Monthly Performance',
        xaxis_title='Month',
        yaxis_title='Profit ($)',
        template='plotly_dark',
        paper_bgcolor='#1a1b1e',
        plot_bgcolor='#242526',
        font=dict(color='#e4e6eb'),
        height=400
    )
    
    # Convert to HTML
    charts = {
        'equity': pio.to_html(equity_fig, include_plotlyjs=False, div_id='equity-chart'),
        'winrate': pio.to_html(winrate_fig, include_plotlyjs=False, div_id='winrate-chart'),
        'distribution': pio.to_html(profit_dist_fig, include_plotlyjs=False, div_id='distribution-chart'),
        'monthly': pio.to_html(monthly_fig, include_plotlyjs=False, div_id='monthly-chart')
    }
    
    return render_template('performance_charts.html', charts=charts)

@app.route('/market-charts/<path:market>')
def market_charts(market):
    """Display charts and analytics for a specific market"""
    import plotly.graph_objs as go
    import plotly.io as pio
    
    # Get all trades for this market
    trades = Trade.query.filter_by(market=market).order_by(Trade.id).all()
    
    if not trades:
        return render_template('market_charts.html', market=market, chart_html=None)
    
    # Prepare data for charts
    dates = [f"{trade.date} {trade.time}" for trade in trades]
    profit_usd = [trade.profit_usd for trade in trades]
    profit_pct = [trade.profit_pct for trade in trades]
    fvg_points = [trade.fvg_points for trade in trades]
    sl_points = [trade.sl_points for trade in trades]
    
    # Calculate cumulative profit
    cumulative_profit = []
    cumsum = 0
    for profit in profit_usd:
        cumsum += profit
        cumulative_profit.append(cumsum)
    
    # Color code points based on profit
    colors = ['#10b981' if p > 0 else '#ef4444' if p < 0 else '#f59e0b' for p in profit_usd]
    
    # Create hover text with trade details
    hover_text = [
        f"Date: {trade.date} {trade.time}<br>"
        f"Result: {trade.result}<br>"
        f"Setup: {trade.setup}<br>"
        f"Order: {trade.order}<br>"
        f"Profit: ${trade.profit_usd:.2f}"
        for trade in trades
    ]
    
    # Create initial figure with Profit ($)
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=profit_usd,
        mode='lines+markers',
        name='Profit ($)',
        line=dict(color='#2374e1', width=2),
        marker=dict(size=8, color=colors, line=dict(width=2, color='#e4e6eb')),
        hovertext=hover_text,
        hoverinfo='text'
    ))
    
    # Update layout for dark theme
    fig.update_layout(
        plot_bgcolor='#1a1b1e',
        paper_bgcolor='#242526',
        font=dict(color='#e4e6eb', family='Roboto', size=13),
        xaxis=dict(
            gridcolor='#3a3b3c',
            showline=False,
            tickangle=45,
            tickfont=dict(size=12)
        ),
        yaxis=dict(
            gridcolor='#3a3b3c',
            showline=False,
            tickfont=dict(size=13),
            title=dict(font=dict(size=14))
        ),
        hovermode='closest',
        margin=dict(l=60, r=40, t=40, b=120),
        height=660
    )
    
    # Store all data for client-side chart updates
    chart_data = {
        'dates': dates,
        'profit_usd': profit_usd,
        'profit_pct': profit_pct,
        'fvg_points': fvg_points,
        'sl_points': sl_points,
        'cumulative_profit': cumulative_profit,
        'colors': colors,
        'hover_text': hover_text
    }
    
    # Convert figure to HTML
    chart_html = pio.to_html(fig, include_plotlyjs='cdn', div_id='chart', config={'responsive': True})
    
    return render_template('market_charts.html', market=market, chart_html=chart_html, chart_data=chart_data)

@app.route('/settings', methods=['GET', 'POST'])
def settings():
    """Display and update settings page"""
    # Get all trades for statistics
    trades = Trade.query.all()
    total_trades = len(trades)
    
    # Get or create settings
    try:
        app_settings = Settings.query.first()
        if not app_settings:
            app_settings = Settings(initial_capital=0.0)
            db.session.add(app_settings)
            db.session.commit()
    except Exception as e:
        # If Settings table doesn't exist, create it
        db.create_all()
        app_settings = Settings(initial_capital=0.0)
        db.session.add(app_settings)
        db.session.commit()
    
    if request.method == 'POST':
        # Update initial capital
        initial_capital = request.form.get('initial_capital', 0)
        try:
            app_settings.initial_capital = float(initial_capital)
            db.session.commit()
            return redirect(url_for('settings'))
        except ValueError:
            pass
    
    return render_template('settings.html', total_trades=total_trades, settings=app_settings)

@app.route('/export/csv')
def export_csv():
    """Export all trades to CSV file"""
    trades = Trade.query.all()
    
    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)
    
    # Write header
    writer.writerow(['Date', 'Time', 'Market', 'Session', 'Setup', 'Order', 'Liquidity', 'MSS', 
                     'Result', 'Reentry', 'FVG Points', 'SL Points', 'Profit USD', 'Profit %', 'Notes'])
    
    # Write trade data
    for trade in trades:
        writer.writerow([
            trade.date,
            trade.time,
            trade.market,
            trade.session,
            trade.setup,
            trade.order,
            trade.liquidity,
            trade.mss,
            trade.result,
            trade.reentry,
            trade.fvg_points,
            trade.sl_points,
            f"{trade.profit_usd:.2f}",
            f"{trade.profit_pct:.2f}",
            trade.notes or ''
        ])
    
    # Create response
    output.seek(0)
    return Response(
        output.getvalue(),
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment; filename=trades_export.csv'}
    )

@app.route('/export/pdf')
def export_pdf():
    """Export trading report to PDF"""
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT
    
    # Get all trades and calculate stats
    trades = Trade.query.all()
    
    # Get settings for initial capital
    app_settings = Settings.query.first()
    initial_capital = app_settings.initial_capital if app_settings else 0
    
    # Calculate statistics
    total_trades = len(trades)
    wins = sum(1 for t in trades if t.result == 'Win')
    losses = sum(1 for t in trades if t.result == 'Loss')
    break_evens = sum(1 for t in trades if t.result == 'Break Even')
    total_profit = sum(t.profit_usd for t in trades)
    current_capital = initial_capital + total_profit
    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
    
    # Risk metrics
    win_trades = [t for t in trades if t.result == 'Win']
    loss_trades = [t for t in trades if t.result == 'Loss']
    avg_win = sum(t.profit_usd for t in win_trades) / len(win_trades) if win_trades else 0
    avg_loss = sum(t.profit_usd for t in loss_trades) / len(loss_trades) if loss_trades else 0
    gross_profit = sum(t.profit_usd for t in win_trades)
    gross_loss = abs(sum(t.profit_usd for t in loss_trades))
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0
    
    # Create PDF in memory
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=0.5*inch, leftMargin=0.5*inch,
                           topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Container for elements
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2374e1'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    elements.append(Paragraph("Trading Performance Report", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Summary Statistics
    elements.append(Paragraph("Performance Summary", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    summary_data = [
        ['Metric', 'Value'],
        ['Total Trades', str(total_trades)],
        ['Wins', str(wins)],
        ['Losses', str(losses)],
        ['Break Evens', str(break_evens)],
        ['Win Rate', f'{win_rate:.1f}%'],
        ['Total Profit', f'${total_profit:.2f}'],
        ['Current Capital', f'${current_capital:.2f}'],
        ['Average Win', f'${avg_win:.2f}'],
        ['Average Loss', f'${avg_loss:.2f}'],
        ['Profit Factor', f'{profit_factor:.2f}']
    ]
    
    summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2374e1')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
    ]))
    
    elements.append(summary_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Trade History
    elements.append(Paragraph("Trade History", styles['Heading2']))
    elements.append(Spacer(1, 0.1*inch))
    
    # Prepare trade data (limit to recent 50 trades for PDF size)
    recent_trades = sorted(trades, key=lambda x: x.id, reverse=True)[:50]
    
    trade_data = [['Date', 'Market', 'Setup', 'Result', 'Profit $', 'Profit %']]
    for trade in recent_trades:
        trade_data.append([
            trade.date,
            trade.market[:15],  # Truncate long market names
            trade.setup[:20],   # Truncate long setup names
            trade.result,
            f'${trade.profit_usd:.2f}',
            f'{trade.profit_pct:.2f}%'
        ])
    
    trade_table = Table(trade_data, colWidths=[0.9*inch, 1.2*inch, 1.5*inch, 0.9*inch, 0.9*inch, 0.9*inch])
    trade_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2374e1')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f8f8')])
    ]))
    
    elements.append(trade_table)
    
    # Add note about trade limit
    if len(trades) > 50:
        elements.append(Spacer(1, 0.1*inch))
        note_style = ParagraphStyle('Note', parent=styles['Normal'], fontSize=8, textColor=colors.grey)
        elements.append(Paragraph(f"Note: Showing 50 most recent trades out of {len(trades)} total trades.", note_style))
    
    # Build PDF
    doc.build(elements)
    
    # Get PDF data
    buffer.seek(0)
    pdf_data = buffer.getvalue()
    buffer.close()
    
    # Return PDF
    return Response(
        pdf_data,
        mimetype='application/pdf',
        headers={'Content-Disposition': 'attachment; filename=trading_report.pdf'}
    )

@app.route('/backup/download')
def backup_download():
    """Download database backup"""
    import shutil
    from datetime import datetime as dt
    
    db_path = 'trades.db'
    if not os.path.exists(db_path):
        return "Database not found", 404
    
    # Create backup in memory
    backup_buffer = io.BytesIO()
    with open(db_path, 'rb') as f:
        backup_buffer.write(f.read())
    backup_buffer.seek(0)
    
    # Generate filename with timestamp
    timestamp = dt.now().strftime('%Y%m%d_%H%M%S')
    filename = f'trades_backup_{timestamp}.db'
    
    return send_file(
        backup_buffer,
        mimetype='application/x-sqlite3',
        as_attachment=True,
        download_name=filename
    )

@app.route('/backup/restore', methods=['POST'])
def backup_restore():
    """Restore database from backup file"""
    if 'backup_file' not in request.files:
        return redirect(url_for('settings'))
    
    file = request.files['backup_file']
    if file.filename == '':
        return redirect(url_for('settings'))
    
    if file and file.filename.endswith('.db'):
        try:
            # Save uploaded file temporarily
            temp_path = 'temp_restore.db'
            file.save(temp_path)
            
            # Verify it's a valid SQLite database
            conn = sqlite3.connect(temp_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='trade'")
            if not cursor.fetchone():
                conn.close()
                os.remove(temp_path)
                return "Invalid backup file: no trade table found", 400
            conn.close()
            
            # Backup current database before replacing
            if os.path.exists('trades.db'):
                from datetime import datetime as dt
                timestamp = dt.now().strftime('%Y%m%d_%H%M%S')
                shutil.copy('trades.db', f'trades_backup_pre_restore_{timestamp}.db')
            
            # Replace current database with backup
            shutil.move(temp_path, 'trades.db')
            
            return redirect(url_for('settings'))
        except Exception as e:
            if os.path.exists('temp_restore.db'):
                os.remove('temp_restore.db')
            return f"Restore failed: {str(e)}", 500
    
    return "Invalid file", 400

@app.route('/api/trades-by-date')
def api_trades_by_date():
    """API endpoint to get trades for a specific date"""
    date = request.args.get('date', '')
    
    if not date:
        return {'error': 'No date provided'}, 400
    
    # Get trades for the specified date
    trades = Trade.query.filter_by(date=date).order_by(Trade.time).all()
    
    # Convert trades to JSON
    trades_data = []
    for trade in trades:
        trades_data.append({
            'id': trade.id,
            'market': trade.market,
            'time': trade.time,
            'setup': trade.setup,
            'order': trade.order,
            'result': trade.result,
            'profit_usd': trade.profit_usd,
            'profit_pct': trade.profit_pct
        })
    
    return {'trades': trades_data}

@app.route('/ai-insights')
def ai_insights():
    """AI Insights page with ML analysis"""
    trades = Trade.query.all()
    
    analyzer = TradeAnalyzer(trades)
    has_enough_data = analyzer.train_model()
    
    feature_importance = None
    best_conditions = None
    
    if has_enough_data:
        feature_importance = analyzer.get_feature_importance_chart_data()
        best_conditions = analyzer.get_best_conditions()
        
    return render_template('ai_insights.html', 
                         has_enough_data=has_enough_data,
                         feature_importance=feature_importance,
                         best_conditions=best_conditions)

@app.route('/statistics')
def statistics():
    """Advanced Statistics page"""
    trades = Trade.query.all()
    
    if not trades:
        return render_template('statistics.html', stats=None)
        
    # Basic Stats
    total_trades = len(trades)
    wins = len([t for t in trades if t.result == 'WIN'])
    losses = len([t for t in trades if t.result == 'LOSS'])
    break_evens = len([t for t in trades if t.result == 'BE'])
    
    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0
    
    # Financial Stats
    gross_profit = sum([t.profit_usd for t in trades if t.profit_usd > 0])
    gross_loss = abs(sum([t.profit_usd for t in trades if t.profit_usd < 0]))
    net_profit = gross_profit - gross_loss
    profit_factor = (gross_profit / gross_loss) if gross_loss > 0 else gross_profit
    
    avg_win = gross_profit / wins if wins > 0 else 0
    avg_loss = gross_loss / losses if losses > 0 else 0
    
    # Advanced Metrics
    
    # Expectancy = (Win % * Avg Win) - (Loss % * Avg Loss)
    win_pct = wins / total_trades if total_trades > 0 else 0
    loss_pct = losses / total_trades if total_trades > 0 else 0
    expectancy = (win_pct * avg_win) - (loss_pct * avg_loss)
    
    # SQN (System Quality Number)
    # SQN = (Expectancy / Std Dev of R) * Sqrt(N)
    # We'll use Profit USD as R for simplicity if R is not defined, 
    # or better: R-multiple = profit / risk. 
    # If sl_points is 0, we can't calc R. Let's use raw profit std dev.
    import numpy as np
    profits = [t.profit_usd for t in trades]
    std_dev = np.std(profits) if len(profits) > 1 else 1
    sqn = (expectancy / std_dev * np.sqrt(total_trades)) if std_dev > 0 else 0
    
    # Kelly Criterion
    # K% = W - ( (1 - W) / R ) where W is win probability, R is Win/Loss ratio
    win_loss_ratio = avg_win / avg_loss if avg_loss > 0 else 0
    kelly_pct = 0
    if win_loss_ratio > 0:
        kelly_pct = win_pct - ((1 - win_pct) / win_loss_ratio)
    kelly_pct = max(0, kelly_pct * 100) # Display as percentage, floor at 0
    
    stats = {
        'total_trades': total_trades,
        'wins': wins,
        'losses': losses,
        'break_evens': break_evens,
        'win_rate': round(win_rate, 2),
        'net_profit': round(net_profit, 2),
        'profit_factor': round(profit_factor, 2),
        'avg_win': round(avg_win, 2),
        'avg_loss': round(avg_loss, 2),
        'expectancy': round(expectancy, 2),
        'sqn': round(sqn, 2),
        'kelly_pct': round(kelly_pct, 2),
        'largest_win': round(max(profits) if profits else 0, 2),
        'largest_loss': round(min(profits) if profits else 0, 2)
    }
    
    return render_template('statistics.html', stats=stats)

@app.route('/api/predict-win', methods=['POST'])
def predict_win():
    """API endpoint for win probability prediction"""
    data = request.json
    trades = Trade.query.all()
    
    analyzer = TradeAnalyzer(trades)
    if not analyzer.train_model():
        return jsonify({'error': 'Not enough data to train model'}), 400
        
    probability = analyzer.predict_probability(data)
    
    return jsonify({
        'probability': probability,
        'message': f"Based on historical data, this trade has a {probability}% chance of winning."
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
