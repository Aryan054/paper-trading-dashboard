from django.db import models

# Create your models here.
from django.db import models

class StockData(models.Model):
    symbol = models.CharField(max_length=10)
    date = models.DateField()
    open_price = models.DecimalField(max_digits=10, decimal_places=4)
    high_price = models.DecimalField(max_digits=10, decimal_places=4)
    low_price = models.DecimalField(max_digits=10, decimal_places=4)
    close_price = models.DecimalField(max_digits=10, decimal_places=4)
    volume = models.BigIntegerField()

    class Meta:
        unique_together = ('symbol', 'date') # Ensure no duplicate entries for symbol/date
        ordering = ['date']

    def __str__(self):
        return f"{self.symbol} - {self.date}"

class Trade(models.Model):
    symbol = models.CharField(max_length=10)
    trade_type = models.CharField(max_length=4, choices=[('BUY', 'Buy'), ('SELL', 'Sell')]) # BUY or SELL
    entry_price = models.DecimalField(max_digits=10, decimal_places=4)
    exit_price = models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    entry_date = models.DateTimeField(auto_now_add=True)
    exit_date = models.DateTimeField(null=True, blank=True)
    quantity = models.IntegerField()
    pnl = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True) # Profit/Loss
    is_backtest = models.BooleanField(default=True) # True for backtest, False for paper trade

    def __str__(self):
        return f"{self.trade_type} {self.quantity} of {self.symbol} at {self.entry_price}"

class PaperPortfolio(models.Model):
    cash = models.DecimalField(max_digits=15, decimal_places=2, default=100000.00) # Starting cash
    # You might add fields like total_value, last_update, etc.

    def __str__(self):
        return f"Portfolio Cash: {self.cash}"

class PaperHolding(models.Model):
    portfolio = models.ForeignKey(PaperPortfolio, on_delete=models.CASCADE, related_name='holdings')
    symbol = models.CharField(max_length=10)
    quantity = models.IntegerField()
    average_buy_price = models.DecimalField(max_digits=10, decimal_places=4)
    
    class Meta:
        unique_together = ('portfolio', 'symbol') # One holding per symbol per portfolio

    def __str__(self):
        return f"{self.symbol}: {self.quantity} shares"