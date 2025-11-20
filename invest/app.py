from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trades.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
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
    
    def __repr__(self):
        return f'<Trade {self.id}: {self.market} - {self.result}>'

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
    
    # Filter trades by time range
    now = datetime.now()
    if time_range == 'day':
        cutoff_date = now - timedelta(days=1)
    elif time_range == 'week':
        cutoff_date = now - timedelta(weeks=1)
    elif time_range == 'month':
        cutoff_date = now - timedelta(days=30)
    elif time_range == 'quarter':
        cutoff_date = now - timedelta(days=90)
    elif time_range == 'year':
        cutoff_date = now - timedelta(days=365)
    else:
        cutoff_date = None
    
    if cutoff_date:
        trades = []
        for trade in all_trades:
            try:
                # Parse DD/MM/YYYY format
                trade_date = datetime.strptime(trade.date, '%d/%m/%Y')
                if trade_date >= cutoff_date:
                    trades.append(trade)
            except ValueError:
                continue
    else:
        trades = all_trades
    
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
    
    stats = {
        'total_trades': total_trades,
        'wins': wins,
        'losses': losses,
        'break_evens': break_evens,
        'total_profit': total_profit,
        'win_rate': win_rate,
        'current_capital': current_capital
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
                         session_win_rates=session_win_rates, time_range=time_range)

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
    """Display trade history page with all trades"""
    # Get all trades from database
    trades = Trade.query.order_by(Trade.id.desc()).all()
    
    return render_template('trade_history.html', trades=trades)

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
        
        db.session.commit()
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
            setup_photo=request.form.get('setup_photo') or None
        )
        db.session.add(new_trade)
        db.session.commit()
        return redirect(url_for('trade_history'))
    
    return render_template('add_trade.html')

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

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
