# trading_app/urls.py
from django.urls import path
from .views import (
    StockDataView, StrategySignalView, BacktestView, 
    LiveDataView, PaperTradeView, PaperTradesHistoryView
)

urlpatterns = [
    path('data/<str:symbol>/', StockDataView.as_view(), name='stock_data'),
    path('signals/<str:symbol>/', StrategySignalView.as_view(), name='strategy_signals'),
    path('backtest/', BacktestView.as_view(), name='run_backtest'),
    path('live/<str:symbol>/', LiveDataView.as_view(), name='live_data'),
    path('paper_trade/', PaperTradeView.as_view(), name='paper_trade'),
    path('paper_trades/history/', PaperTradesHistoryView.as_view(), name='paper_trades_history'),
]