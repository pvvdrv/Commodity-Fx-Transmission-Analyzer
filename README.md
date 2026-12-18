# Commodity-FX Transmission Analyzer

South Africa is a small, open economy. Things that happen far away, like a jump in metal prices or a rise in US interest rates, can quickly show up in its currency, the rand, and in what its government pays to borrow.

This project looks at **two roads** that shocks from the outside world take into South Africa:

**1. The trade road.** South Africa earns many of its dollars by selling gold, platinum, coal and iron ore, and it buys almost all of its oil from abroad. When commodity prices change, so does the number of dollars flowing in and out of the country. More dollars coming in should make the rand stronger. More going out should make it weaker.

**2. The money road.** Investors around the world move money in and out of countries like South Africa depending on how safe they feel. When US interest rates rise, safe US bonds become more attractive. When investors get scared, they pull money out of riskier places. Either way, money leaves South Africa: the rand weakens, and the government has to pay a higher interest rate to borrow. When that rate goes up, the government bonds people already own lose value.

This project measures how much each road matters. It asks:

1. Which road moves the rand, and which moves South African bond yields?
2. How big is each shock, and how long does it last?
3. Have these links changed over the last 26 years?
4. What does all this mean in dollars for someone who owns South African government bonds, with and without protection against the rand?

**The goal is to understand how a shock travels through the economy, not to predict markets.**

---

## How the Project Flows

The project goes through five steps, each building on the one before:

| Step | What it does | Question it answers |
| :--- | :--- | :--- |
| 1. Monthly changes | Turns prices and rates into monthly changes, and checks they are steady | Is the data ready to use? |
| 2. Export price index | Combines gold, platinum, coal and iron ore into one price | What is South Africa earning from its exports? |
| 3. Simple regressions | Measures how the rand and interest rates move with each force in the same month | What is the link right away, and has it changed? |
| 4. The main model | Follows a shock over the next 12 months | How does a shock spread, and which force matters most? |
| 5. The investor | Turns the results into dollar gains and losses on a bond | What does it mean for real money? |

---

## The Data

All the data is free, monthly, and starts in January 2000, which is when South Africa's central bank began targeting inflation.

**From the World Bank.** The World Bank publishes a free monthly sheet of commodity prices, known as the "Pink Sheet". It needs no account or key.

| What | Why we need it |
| :--- | :--- |
| Brent oil | This is what South Africa pays for. |
| Gold | One of South Africa's biggest exports. |
| Platinum | South Africa mines most of the world's platinum. |
| South African coal | The price at Richards Bay, South Africa's main coal port. |
| Iron ore | Another large export. |

**From FRED.** FRED is the free economic database run by the Federal Reserve Bank of St. Louis.

| What | Why we need it | Code |
| :--- | :--- | :--- |
| The VIX | Often called the "fear index". It rises when investors are worried. | `VIXCLS` |
| US 10-year bond yield | The interest rate on US government bonds. When it rises, safe US bonds pull money away from riskier countries. | `GS10` |
| Rand per US dollar | How many rand it takes to buy one dollar. A higher number means a weaker rand. | `EXSFUS` |
| South Africa 10-year bond yield | The interest rate the South African government pays to borrow for ten years. | `IRLTLT01ZAM156N` |
| US 3-month interest rate | Needed to work out the cost of protecting against the rand. | `TB3MS` |
| South Africa 3-month interest rate | As above, for South Africa. | `IR3TIB01ZAM156N` |

A **bond yield** is the yearly return you get from buying a bond at today's price and holding it. When the yield goes up, the bond's price goes down, and the other way round.

---

## How It Works

### Step 1: Monthly changes

Prices and rates drift a long way over time. Oil, for example, has been below $20 and above $130 since 2000. If we compared these raw levels, we would mostly see two things trending together, even if one does not really affect the other. So instead we look at **how much each one changes from month to month**.

For prices (oil, metals, the rand), we use the percentage change:

$$
\text{Change} = \left( \frac{\text{This month}}{\text{Last month}} - 1 \right) \times 100
$$

For yields, interest rates and the VIX, which are already in percentages or points, we just take the difference:

$$
\text{Change} = \text{This month} - \text{Last month}
$$

*Example: oil goes from $80 to $86. That is a 7.5% change. A yield that goes from 9.0% to 9.3% has changed by 0.3 points.*

**Checking the changes are steady.** The methods we use later assume each series moves around a steady average, without drifting off. To check this, we split the 26 years in half and compare the two halves. For each series, we look at the average change and the typical size of a change (the standard deviation). If both halves look roughly alike, the series is steady enough to use.

### Step 2: One price for what South Africa sells

Instead of putting four separate export prices into the model, we combine them into one **export price index**. It works like a shopping basket: each commodity counts according to how much of it South Africa sells.

$$
\text{Export price change} = w_1 \times \text{Gold change} + w_2 \times \text{Platinum change} + w_3 \times \text{Coal change} + w_4 \times \text{Iron ore change}
$$

The weights $w_1$ to $w_4$ are each commodity's share of South Africa's exports of the four, so they add up to 1. They use South Africa's 2025 export values, as listed by [World's Top Exports](https://www.worldstopexports.com/south-africas-top-10-exports), and stay fixed for the whole period.

| Export | 2025 exports | Weight |
| :--- | ---: | ---: |
| Platinum and related metals | $11.86 billion | 36% |
| Gold | $9.18 billion | 28% |
| Iron ore | $6.14 billion | 19% |
| Coal | $5.54 billion | 17% |

*Example: if gold is 30% of the basket and gold rises 10% while the others stay the same, the index rises 3%.*

Using one index keeps the model small, and lets us compare one clear thing South Africa buys (oil) against one clear thing it sells.

### Step 3: Simple regressions

Before the main model, we start with a simple question: **in the same month, how much does the rand move when each of the other forces moves?**

A regression finds the line that best fits the data. Here, it tells us how much the rand tends to move for each one-unit move in oil, export prices, US rates and the VIX, while holding the others fixed:

$$
\text{Rand change} = a + b_1 \times \text{Oil change} + b_2 \times \text{Export price change} + b_3 \times \text{US rate change} + b_4 \times \text{VIX change} + \text{error}
$$

Each $b$ is a **sensitivity**. It works like a beta in finance.

*Example: if $b_1 = 0.15$, then in months when oil rose 10%, the rand was on average 1.5% weaker.*

The **$R^2$** tells us how much of the rand's movement these four forces explain together, from 0% (nothing) to 100% (everything). We run the same regression for the South African bond yield.

**Has the link changed?** A single regression over 26 years gives one answer for the whole period. But oil might have mattered a lot in the 2000s and less later on. So we also run a **rolling regression**: take the first 5 years of data (January 2000 to December 2004), run the regression, and record the $b$'s. Then move the window forward by one month and do it again, all the way to the latest month. Plotting the $b$'s over time shows whether the link has stayed the same, and when it shifted.

### Step 4: The main model

The regressions only look at what happens in the same month. But a shock can take time to spread. An oil jump this month might weaken the rand next month, and push up interest rates the month after.

To follow this, we use a **vector autoregression**, or VAR. The idea is simple: each month's change in each series is explained by what happened to all of the series over the last few months. In effect, it is six regressions run side by side, one for each series.

$$
y_t = c + A_1 \, y_{t-1} + A_2 \, y_{t-2} + \dots + A_p \, y_{t-p} + e_t
$$

- $y_t$ is the list of this month's six changes: VIX, US rate, oil, export prices, rand and South African yield.
- $A_1, A_2, \dots$ show how much last month, the month before, and so on matter.
- $p$ is how many months back the model looks. A standard score called AIC picks it, up to 6 months.
- $e_t$ is the **surprise**: the part of this month that the past could not explain.

**The order of events.** Surprises often happen in the same month, so the model needs a rule for what can affect what straight away. We use this order:

**Global fear → US rates → Oil → Export prices → Rand → South African yield**

Anything earlier in the list can move anything later in the same month, but not the other way round. In plain words: the outside world can move South Africa right away, but South Africa is too small to move world oil prices or US interest rates. This is an assumption, so we also run the model with a different order to see if the answers change.

**The shocks.** We give each outside force a surprise jump of a typical size, and follow what happens to the rand and the South African yield over the next 12 months:

- **The trade road:** an **oil** jump, which should cost South Africa dollars, and an **export price** jump, which should bring dollars in
- **The money road:** a **US rate** jump and a **VIX** jump

Each result comes with a **95% range**, the band where the true effect most likely lies. If the range includes zero, the data cannot tell the effect apart from no effect at all, and we say so.

**What matters most.** Finally, we look at all the surprises in the South African yield over 12 months, and measure what share of them comes from each of the six series.

### Step 5: What it means for an investor

Picture a US investor who puts $100 million into a new South African 10-year government bond that pays interest twice a year.

**The bond price.** A bond's price is the value today of all the payments it will make: the regular interest payments, plus the money paid back at the end. Money in the future is worth less than money today, so each payment is discounted using the yield:

$$
P = \sum_{t=1}^{n} \frac{C}{(1+r)^t} + \frac{F}{(1+r)^n}
$$

- $C$ is each interest payment.
- $F$ is the amount paid back at the end.
- $r$ is the yield for each period (half the yearly yield, since it pays twice a year).
- $n$ is the number of payments (20 for 10 years).

**A quicker estimate.** Investors often use a shortcut to see how much the price moves when the yield changes:

$$
\frac{\Delta P}{P} \approx -D \times \Delta y + \frac{1}{2} \times C_x \times (\Delta y)^2
$$

- $\Delta y$ is the change in yield.
- **Duration** ($D$) is how sensitive the price is to the yield. A duration of 6.5 means the price falls about 6.5% when the yield rises by 1 point.
- **Convexity** ($C_x$) is a small correction, because the price does not move in a straight line as the yield changes.

We work out the price both ways and compare them. The shortcut should be very close for small moves and drift off for large ones, and this shows by how much.

**Without protection.** The US investor can lose money in two ways: the bond price falls when the yield rises, and the rand loses value against the dollar, so the bond is worth fewer dollars.

$$
\text{Dollar return} \approx \text{Interest earned} + \text{Price change} - \text{Rand change}
$$

*Example: the yield rises by 0.5 points, the bond has a duration of 6.5, and the rand weakens by 3%. The price falls about 3.25%, so the investor loses about 6% in dollars, before the interest earned that month.*

**With protection.** The investor can remove the rand risk with a **forward contract**: an agreement today on the exact rate at which they will swap rand back into dollars next month. The forward rate is set by the gap between the two countries' interest rates. This is called **covered interest parity**:

$$
F = S \times \frac{1 + r_{SA}/12}{1 + r_{US}/12}
$$

Here $S$ is today's rand per dollar, and $r_{SA}$ and $r_{US}$ are the 3-month interest rates. South African rates are usually higher, so the protection costs about the gap between them each month:

$$
\text{Protected dollar return} \approx \text{Interest earned} + \text{Price change} - \frac{r_{SA} - r_{US}}{12}
$$

Comparing the two shows how much of the risk comes from the bond itself, and how much from the rand.

**Putting numbers on it.** We use these formulas in two ways:

1. **The shocks in dollars.** We feed the rand and yield moves from Step 4 into the formulas, to see what a typical oil or export price shock costs the investor.
2. **The real history.** We work out the investor's dollar return for every month since 2000, with and without protection. Then we find the **worst 1 month in 20**, which is the loss that was only beaten in the worst 5% of months, and the **average loss in those worst months**. This uses what actually happened, instead of assuming returns follow a bell curve.

---

## Results

These results use data from February 2000 to November 2026, which is 322 months. Remember that for the rand, a **negative** number means the rand got **stronger**, because it took fewer rand to buy a dollar.

### Step 1: Are the changes steady?

| Series | First half: average | First half: typical size | Second half: average | Second half: typical size |
| :--- | ---: | ---: | ---: | ---: |
| VIX (points) | -0.04 | 4.36 | 0.04 | 4.64 |
| US rate (points) | -0.03 | 0.23 | 0.02 | 0.19 |
| Oil (%) | 1.28 | 8.82 | 0.52 | 10.59 |
| Export prices (%) | 1.05 | 4.41 | 0.42 | 4.30 |
| Rand (%) | 0.39 | 4.17 | 0.37 | 3.18 |
| SA yield (points) | -0.03 | 0.33 | 0.01 | 0.32 |

The second half starts in July 2013. The averages are all close to zero, and the typical sizes are similar in both halves, so the changes are steady enough to use. Two things did shift: oil has been jumpier since 2013, and the rand has been calmer.

### Step 3: Simple regressions

**The rand** (the four forces explain 25% of its monthly moves):

| Force | Sensitivity | In plain words | Clear? |
| :--- | ---: | :--- | :---: |
| Export prices | -0.23 | A 10% rise goes with a rand 2.3% **stronger** | Yes |
| VIX | 0.24 | A 10-point jump in fear goes with a rand 2.4% **weaker** | Yes |
| Oil | -0.05 | A 10% rise goes with a rand 0.5% **stronger** | Yes, but small |
| US rate | 0.99 | No clear link | No |

**The South African yield** (the four forces explain 22% of its monthly moves):

| Force | Sensitivity | In plain words | Clear? |
| :--- | ---: | :--- | :---: |
| US rate | 0.58 | When the US yield rises 1 point, the South African yield rises about 0.6 points | Yes |
| VIX | 0.03 | A 10-point jump in fear goes with a 0.26-point rise | Yes |
| Oil | 0.00 | No link | No |
| Export prices | 0.00 | No link | No |

"Clear" means the p-value is below 0.05, so the link is unlikely to be chance.

**Has the link changed?** The rolling 5-year regressions show the links move around a lot:

- The rand's sensitivity to **export prices** has ranged from -0.55 to +0.08. It is -0.28 today, which is close to its long-run level.
- The rand's sensitivity to **oil** has ranged from -0.22 to +0.02. Today it is about zero.
- The yield's sensitivity to **US rates** has ranged from about 0 to 1.15. It is 0.46 today.

### Step 4: The main model

The model chose to look back **2 months**. The table shows what a typical surprise does after 12 months:

| Shock (typical size) | Rand after 12 months | Clear? | SA yield after 12 months | Clear? |
| :--- | ---: | :---: | ---: | :---: |
| Oil up 9.0% | 1.3% stronger | Yes | +0.02 points | No |
| Export prices up 4.0% | 1.5% stronger | Yes | 0.00 points | No |
| US rate up 0.20 points | 0.2% stronger | No | +0.12 points | Yes |
| VIX up 4.4 points | 2.2% weaker | Yes | +0.05 points | No |

"Clear" means the 95% range does not include zero. With the commodities placed first in the order, the answers keep the same direction and a similar size. Oil then makes the rand 1.9% stronger and export prices make it 1.8% stronger, so the order is not driving the result.

**What moves South African yields** (share of the yield's surprises over 12 months):

| Source | Share |
| :--- | ---: |
| The yield itself | 56.3% |
| Rand | 16.5% |
| VIX | 13.0% |
| US rate | 12.9% |
| Export prices | 0.8% |
| Oil | 0.4% |

### Step 5: The investor

The latest South African 10-year yield is **8.76%**. A new 10-year bond at that yield has a duration of **6.57** and a convexity of **57.2**.

**Exact price against the shortcut:**

| Yield move | Exact price change | Shortcut | Gap |
| :--- | ---: | ---: | ---: |
| -3 points | +22.57% | +22.29% | -0.27 |
| -1 point | +6.87% | +6.86% | -0.01 |
| +1 point | -6.30% | -6.29% | +0.01 |
| +3 points | -17.37% | -17.14% | +0.23 |

The shortcut is almost perfect for moves of up to 1 point, and only drifts off by about a quarter of a percent for very large moves.

**What a typical shock does to $100 million after 12 months** (not counting interest):

| Shock | Without protection | With protection |
| :--- | ---: | ---: |
| Oil up 9.0% | +$1.17m | -$0.15m |
| Export prices up 4.0% | +$1.51m | -$0.01m |
| US rate up 0.20 points | -$0.53m | -$0.75m |
| VIX up 4.4 points | -$2.43m | -$0.33m |

**The real history**, monthly dollar returns since 2000:

| | Average month | Worst 1 in 20 | Average of worst months | Worst ever |
| :--- | ---: | ---: | ---: | ---: |
| The bond in rand | 0.89% | -1.97% | -3.89% | -10.78% |
| Without protection | 0.67% | -6.44% | -11.02% | -22.48% |
| With protection | 0.44% | -2.39% | -4.33% | -11.18% |

---

## Conclusion

**1. The trade road moves the rand.** South Africa's export prices had the clearest link to the rand, both in the same month and a year later. A 10% rise in gold, platinum, coal and iron ore prices went with a rand about 2.3% stronger.

**2. The money road moves the bonds.** US rates and global fear explain about a quarter of the surprises in the South African yield, while commodities explain only about 1%. When US yields rise by 1 point, South African yields rise by about 0.6 points in the same month. Global fear also travels down this road to the rand: a typical jump in the VIX left the rand 2.2% weaker a year later, and it was the costliest shock for a dollar investor.

**3. Oil surprised us.** South Africa imports nearly all its oil, so a jump in oil should send dollars out and weaken the rand. Instead, a typical oil jump went with a rand 1.3% *stronger* a year later, and this held in both orders. The most likely reason is that oil rarely rises on its own. It tends to go up when the world economy is booming, and that also lifts metal prices and draws investors in. So in practice, oil behaves like the rest of the trade road. The extra cost of imports is real, but it is outweighed by everything that comes with it.

**4. The links change over time.** The rolling regressions show that every link has moved a lot. The rand's sensitivity to oil is about zero today, while its link to export prices is close to its long-run level. The pull of US rates on South African yields has ranged from almost nothing to more than one-for-one.

**5. For a dollar investor, the rand is the bigger risk.** Without protection, the worst 1 month in 20 lost 6.4%, and the worst month ever lost 22.5%. Protecting against the rand cut those to 2.4% and 11.2%, about half or less. But protection is not free: it cost about 0.23% a month in average return, or roughly 2.8% a year.

**What the data could not show.** None of the commodity shocks had a clear effect on bond yields, so we cannot say the trade road reaches South African borrowing costs. And because the links have changed so much, these 26-year averages may not describe the next few years.

---

## Dashboard

The [dashboard](https://pvvdrv.github.io/Commodity-FX-Transmission-Analyzer/) puts the results on one page:

- **The data:** oil, the export price index, the rand and the South African yield since 2000
- **The shocks:** what oil, export prices, US rates and the VIX do to the rand and the yield, with the 95% range
- **Has it changed?** The rolling 5-year sensitivities
- **What matters most:** the share of yield surprises from each force
- **The investor:** returns with and without protection, and the worst months

---

## How to Run It

You need Python 3.11 or newer and a free [FRED API key](https://fred.stlouisfed.org/docs/api/api_key.html). The World Bank data needs no key.

**1. Download the project and install what it needs**

```bash
git clone https://github.com/pvvdrv/Commodity-FX-Transmission-Analyzer.git
cd Commodity-FX-Transmission-Analyzer
pip install -r requirements.txt
```

**2. Save your FRED key**

On Windows, run this and then open a new terminal:

```powershell
setx FRED_API_KEY "your-key-here"
```

On Mac or Linux:

```bash
export FRED_API_KEY="your-key-here"
```

Keep the key private, and never put it in the code.

**3. Run it**

```bash
python dashboard.py
```

On Windows, you may need `py` instead of `python`. This downloads the latest data and saves the page as `docs/index.html`. Each step can also be run on its own:

| File | What it does |
| :--- | :--- |
| `get_data.py` | Downloads the data, builds the export price index, and stops if anything is missing |
| `regressions.py` | Runs the simple and rolling regressions |
| `model.py` | Builds the main model, the shocks and the breakdown |
| `investor.py` | Works out bond prices and dollar returns, with and without protection |
| `dashboard.py` | Builds the dashboard, using the layout in `template.html` |
| `test_analyzer.py` | Checks that the maths works, by running `pytest` |

---

## Limits

- **Monthly averages.** They smooth out fast moves inside a month, so short, sharp shocks look smaller than they were.
- **Platinum stands in for a group.** Much of South Africa's income from platinum mines comes from palladium and rhodium, which the World Bank does not cover.
- **Fixed weights.** The export weights come from one recent year, but South Africa's mix of exports has changed since 2000.
- **The order is an assumption.** Step 4 decides what can affect what within a month. We test a different order, but cannot rule out all others.
- **Very different times.** 2000 to 2026 includes the 2008 crisis, the 2015 change of finance minister, and Covid. The main model assumes the links stay the same throughout, which the rolling regressions help check.
- **Simple protection.** The forward contract ignores fees and the small gaps seen in real markets.
- **The past is not the future.**

---

## References

1. **Lütkepohl, H. (2005). *New Introduction to Multiple Time Series Analysis*. Springer.** The standard guide to VAR models and shocks.
2. **Fabozzi, F. J. (2012). *Bond Markets, Analysis, and Strategies*. Pearson.** Bond pricing, duration and convexity.
3. **Cashin, P., Céspedes, L. F. & Sahay, R. (2004). "Commodity Currencies and the Real Exchange Rate". *Journal of Development Economics*.** Builds a price index of each country's own commodity exports, and shows it moves their currency.
4. **Rey, H. (2013). "Dilemma not Trilemma: The Global Financial Cycle and Monetary Policy Independence". Federal Reserve Bank of Kansas City.** Why US rates and global fear move money in and out of countries like South Africa.
5. **Hull, J. C. (2021). *Options, Futures, and Other Derivatives*. Pearson.** Forward contracts and covered interest parity.

---

*This is an educational project, not investment advice.*
