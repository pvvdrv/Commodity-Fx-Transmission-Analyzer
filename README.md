# Commodity-FX Transmission Analyzer

South Africa buys almost all of its oil from other countries, but it earns a lot of its dollars by selling gold, platinum, coal and iron ore. This means commodity prices pull the country in two directions:

- When **oil** gets more expensive, South Africa has to pay out more dollars.
- When **metals and coal** get more expensive, South Africa earns more dollars.

These flows of dollars show up in two places. The first is the **rand**: when more dollars leave than come in, the rand tends to lose value. The second is the **interest rate** the government pays to borrow. A weaker rand makes imports more expensive, prices rise, and lenders ask for a higher interest rate to make up for it. When that rate goes up, the government bonds people already own lose value.

Commodities are not the only thing that matters. When US interest rates go up, or when investors around the world get scared, money tends to leave countries like South Africa and go somewhere safer. That can hit the rand and the bonds in the same way.

This project tries to separate these forces. It asks:

1. When oil or South Africa's export prices jump, how much do the rand and South African interest rates move, and for how long?
2. Do commodities matter more or less than US interest rates and global fear?
3. Has this link changed over the last 26 years?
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

The weights $w_1$ to $w_4$ are each commodity's share of South Africa's exports of the four, so they add up to 1. They come from South Africa's official trade figures and stay fixed for the whole period.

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

- an **oil** jump, which should cost South Africa dollars
- an **export price** jump, which should bring dollars in
- a **US rate** jump and a **VIX** jump, for comparison

Each result comes with a **95% range**, the band where the true effect most likely lies. If the range includes zero, the data cannot tell the effect apart from no effect at all, and we say so.

**What matters most.** Finally, we look at all the surprises in the South African yield over 12 months, and measure what share of them comes from each of the six series.
