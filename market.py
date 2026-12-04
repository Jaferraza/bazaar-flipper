from decimal import Decimal, ROUND_HALF_UP

SELL_TAX = Decimal("0.01")
CENT = Decimal("0.01")

def estimate_flip(buy_price, sell_price, quantity):
    buy = Decimal(buy_price)
    sell = Decimal(sell_price)
    profit = sell - buy - sell * SELL_TAX
    budget = buy * quantity

    return {
        "netprofitperunit": str(profit.quantize(CENT, rounding=ROUND_HALF_UP)),
        "requiredBudget": str(budget.quantize(CENT, rounding=ROUND_HALF_UP))
    }

print(estimate_flip("100", "125", 20))