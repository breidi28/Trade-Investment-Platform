import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
import io
import base64

class TradeAnalyzer:
    def __init__(self, trades):
        self.trades = trades
        self.df = self._prepare_data()
        self.model = None
        self.encoders = {}
        self.feature_importance = {}
        self.is_trained = False
        
    def _prepare_data(self):
        if not self.trades:
            return pd.DataFrame()
            
        data = []
        for trade in self.trades:
            data.append({
                'market': trade.market,
                'session': trade.session,
                'setup': trade.setup,
                'order': trade.order,
                'liquidity': trade.liquidity,
                'mss': trade.mss,
                'result': 1 if trade.result == 'WIN' else 0,
                'profit_usd': trade.profit_usd,
                'fvg_points': trade.fvg_points,
                'sl_points': trade.sl_points
            })
            
        return pd.DataFrame(data)

    def train_model(self):
        if len(self.df) < 10:  # Need minimum data
            return False
            
        # Features to use for prediction
        categorical_features = ['market', 'session', 'setup', 'order', 'liquidity', 'mss']
        numerical_features = ['fvg_points', 'sl_points']
        
        X = self.df[numerical_features].copy()
        
        # Encode categorical variables
        for col in categorical_features:
            le = LabelEncoder()
            # Fit on all known values plus 'Unknown' to handle new data gracefully
            unique_vals = self.df[col].unique().tolist()
            le.fit(unique_vals + ['Unknown'])
            self.encoders[col] = le
            X[col] = le.transform(self.df[col])
            
        y = self.df['result']
        
        # Train Random Forest
        self.model = RandomForestClassifier(n_estimators=100, random_state=42, max_depth=5)
        self.model.fit(X, y)
        
        # Calculate Feature Importance
        importances = self.model.feature_importances_
        feature_names = numerical_features + categorical_features
        self.feature_importance = dict(zip(feature_names, importances))
        self.feature_importance = dict(sorted(self.feature_importance.items(), key=lambda item: item[1], reverse=True))
        
        self.is_trained = True
        return True

    def get_feature_importance_chart_data(self):
        if not self.is_trained:
            return None
            
        labels = list(self.feature_importance.keys())
        values = list(self.feature_importance.values())
        return {'labels': labels, 'values': values}

    def predict_probability(self, params):
        """
        Predict win probability for a set of parameters.
        params: dict with keys matching categorical_features + numerical_features
        """
        if not self.is_trained:
            return 0.0
            
        input_data = {}
        
        # Handle numerical
        input_data['fvg_points'] = [float(params.get('fvg_points', 0))]
        input_data['sl_points'] = [float(params.get('sl_points', 0))]
        
        # Handle categorical
        for col in ['market', 'session', 'setup', 'order', 'liquidity', 'mss']:
            val = params.get(col, 'Unknown')
            if val not in self.encoders[col].classes_:
                val = 'Unknown' # Fallback if we haven't seen this category
            input_data[col] = [self.encoders[col].transform([val])[0]]
            
        # Create DataFrame for prediction to ensure column order matches training
        X_pred = pd.DataFrame(input_data)
        
        # Predict probability of class 1 (Win)
        prob = self.model.predict_proba(X_pred)[0][1]
        return round(prob * 100, 1)

    def get_best_conditions(self):
        if self.df.empty:
            return {}
            
        insights = {}
        
        # Best Session
        session_stats = self.df.groupby('session')['result'].agg(['mean', 'count'])
        session_stats = session_stats[session_stats['count'] >= 3] # Min 3 trades
        if not session_stats.empty:
            best_session = session_stats['mean'].idxmax()
            win_rate = session_stats.loc[best_session, 'mean'] * 100
            insights['best_session'] = {'name': best_session, 'win_rate': round(win_rate, 1)}
            
        # Best Setup
        setup_stats = self.df.groupby('setup')['result'].agg(['mean', 'count'])
        setup_stats = setup_stats[setup_stats['count'] >= 3]
        if not setup_stats.empty:
            best_setup = setup_stats['mean'].idxmax()
            win_rate = setup_stats.loc[best_setup, 'mean'] * 100
            insights['best_setup'] = {'name': best_setup, 'win_rate': round(win_rate, 1)}
            
        # Best Market
        market_stats = self.df.groupby('market')['result'].agg(['mean', 'count'])
        market_stats = market_stats[market_stats['count'] >= 3]
        if not market_stats.empty:
            best_market = market_stats['mean'].idxmax()
            win_rate = market_stats.loc[best_market, 'mean'] * 100
            insights['best_market'] = {'name': best_market, 'win_rate': round(win_rate, 1)}
            
        return insights
