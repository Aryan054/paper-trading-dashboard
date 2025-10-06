# trading_app/serializers.py
from rest_framework import serializers
from .models import StockData, Trade, PaperPortfolio, PaperHolding

class StockDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockData
        fields = '__all__'

class TradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trade
        fields = '__all__'

class PaperHoldingSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaperHolding
        fields = '__all__'

class PaperPortfolioSerializer(serializers.ModelSerializer):
    holdings = PaperHoldingSerializer(many=True, read_only=True)
    class Meta:
        model = PaperPortfolio
        fields = '__all__'