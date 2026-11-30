"""Step 6: answer the retailer question and the three 'tricky' questions with executed code
(explicit arithmetic / string operations instead of predicted text). Run: python executed_code_checks.py"""
from decimal import Decimal, ROUND_HALF_UP
import math

# 1) Which decimal is larger?
a, b = Decimal("9.11"), Decimal("9.9")
print("Larger of 9.11 and 9.9:", max(a, b))

# 2) Count the r's in strawberry
word = "strawberry"
print("Number of 'r' in strawberry:", word.count("r"), "at positions", [i + 1 for i, ch in enumerate(word) if ch == "r"])

# 3) Every third character of Ubiquitous, starting with the first
w = "Ubiquitous"
print("Every third character of Ubiquitous:", w[::3], "(positions 1, 4, 7, 10)")

# 4) Retailer profit (exact decimals; round only the final amount)
units, cost = 1247, Decimal("38.75")
sold = math.floor(units * 83 / 100)                      # 1,035.01 -> 1,035
returned = math.floor(sold * 7 / 100)                    # 72.45 -> 72
net_price = Decimal("64.90") * (1 - Decimal("0.12"))     # 57.112
unsold = units - sold                                    # returned units cannot be resold
revenue = sold * net_price
refunds = returned * net_price
clearance = unsold * Decimal("21.40")
purchase = units * cost
shipping = units * Decimal("2.85")
fixed = Decimal("6730")
profit = revenue - refunds + clearance - purchase - shipping - fixed
rows = [("Units sold (floor 83% of 1,247)", sold), ("Units returned (floor 7% of sold)", returned),
        ("Unsold units sold at €21.40", unsold), ("Net selling price (64.90 × 0.88)", net_price),
        ("Sales revenue", revenue), ("Refunds", -refunds), ("Clearance revenue", clearance),
        ("Purchase cost", -purchase), ("Shipping", -shipping), ("Fixed costs", -fixed)]
for k, v in rows: print(f"{k:<36}{v:>14}")
print(f"{'FINAL PROFIT (EUR)':<36}{profit.quantize(Decimal('0.01'), ROUND_HALF_UP):>14}")
