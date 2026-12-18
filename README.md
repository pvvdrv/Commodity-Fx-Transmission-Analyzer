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
