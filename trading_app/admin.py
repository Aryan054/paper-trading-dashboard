from django.contrib import admin
from .models import StockData, Trade, PaperPortfolio, PaperHolding
# Register your models here.

admin.site.register(StockData)
admin.site.register(Trade)
admin.site.register(PaperPortfolio)
admin.site.register(PaperHolding)