# Taxes folded into the land tax: cash for owners, and prices

**Status (30 December 2026).** Decided by Patrick. Code: `src/france_2040/macro/land_prices.py`, used by the accounts (`macro/lvt_housing.py`) and by the
household results (`dynamic/home_prices.py`). Tests: `tests/test_land_prices.py`.

## The question

The packages replace several taxes by a land tax at equal yield. Owners stop paying the first and start paying the second. Buyers know it, so prices move for both reasons. Until
30 December only one side was counted: what an owner who only has a home pays more. The money of the other abolished taxes (on rents, capital gains, large property) did not come back anywhere in prices.

## Where the money goes

1. **Cash.** What each household stops paying, less its land tax, is in its income every year, through `policyengine-fr`. It pays VAT on what it spends of it.
2. **Prices.** Buyers pay for lasting cash. 80 % of its value for ever shows in prices (60 to 100 %; real rate 3.5 %): the values of the budget simulator (decision D12).
   - All abolished taxes come back to **land**, whose quantity is fixed.
   - Except part of the **present property taxes** (property tax, second homes), which also fall on buildings: that part raises the price of **buildings**. Less than their part of the value,
     because more can be built and prices then return to cost.

| Billions of 2025 a year, households | S1 | S2 | S2 with wealth tax | S3 | S3 with wealth tax |
|---|---|---|---|---|---|
| Taxes abolished less land tax paid (policyengine-fr) | 1.3 | 0.4 | 1.0 | 5.3 | 5.9 |

Households pay less because companies, which own 31 % of the land taxed, pay more.

| Change of price after the swap | S2 with wealth tax (supply shock) | S3 with wealth tax (full package) |
|---|---|---|
| Land of households | −4.5 % | −1.9 % |
| Buildings | +4.2 % | +4.2 % |
| Homes, both together | +0.2 % | +1.5 % |

Land still falls a little: it bears all of the new tax and gets back only part of the old property tax.

**The assumption that matters least and is least known:** the part of the present property taxes that belongs to buildings. It lies between 0 and 0.55 (the building's part of the value). We take the middle, 0.27, with no source (`lvt.capi.part_bati_retenue`, budget simulator). It moves money
between land and buildings, not the price of homes as a whole.

## The land tax that comes on top

Both packages add a land tax to finance cuts in contributions. It is set on land at the prices above, and lowers them again. The accounts now use 80 % as well, instead of 100 % (Patrick, 30 December).

| | Supply shock | Full package |
|---|---|---|
| Yield, billions a year | 22.8 | 26.6 |
| Rate, % of the value of land, before / now | 0.64 / 0.65 | 0.77 / 0.75 |
| Fall in the price of land, before / now | −15.5 / −12.5 % | −18.0 / −14.1 % |

The yield is a goal, so the rate adapts: **deficit and debt do not change**.

| Price of homes, land taxes together | Supply shock | Full package |
|---|---|---|
| Yesterday's version, one side counted | −6.9 % | −9.2 % |
| Now | −5.2 % | −4.8 % |

## Not counted

- What companies do about paying 1 to 6 bn more: prices, pay, investment.
- One price for all homes. In fact homes to let gain more than others in S3, where the tax on rents ends, and places where land is dear lose more. An owner who only has a home pays a little more
  each year (about 0.1 % of its value) while its price hardly moves.
- Transfer duties are spread over all owners and years.
- Rents: none of this changes them here.
- At a fixed rate the swap would cost about 0.1 % of GDP a year, because the price of land falls: the budget simulator counts it (its #110, same rule and same values since 30 December). Here the rate rises to keep the yield.
