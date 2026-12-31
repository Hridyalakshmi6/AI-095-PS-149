# AI-095 · PS-149: Accounts-Payable Payment Run Engine with Dynamic Discounting

Capstone project, 10 SECONDS. Domain: Corporate Finance (Accounts Payable). Language: Python 3.10+.

## What the project is about

A company owes money to many vendors and pays them in weekly "payment runs". This project is the back-end engine that decides **which bills to pay, how much to pay on each, and in what order**, without crossing the day's cash limit. It is driven by command files and has no user interface.

For each run the engine:

1. Leaves out bills on hold.
2. Works out each bill's due date, including the 45-day limit for MSME (small business) vendors.
3. Subtracts debit notes and TDS (tax deducted at source).
4. Takes an early-payment discount when it is worth it.
5. Prioritises bills within the cash limit, deferring or part-paying some.
6. Combines each vendor's bills into one RTGS or NEFT payment instruction.
7. Updates vendor ledgers and MSME interest, and prints the reports.

## Team and division of work

Team AI-095, section 6BTCSDS.

| Member | Register number | Responsibility | Business rules | Modules |
|---|---|---|---|---|
| Gudisa Hasya Reddy | 2462327 | Loading, validation, commands, holds, due dates, MSME interest | BR-01 to BR-04, BR-19, BR-20 | `loader.py`, `commands.py`, `eligibility.py`, `interest.py` |
| Hridyalakshmi P M | 2462328 | Debit notes, TDS, discounts, net payable | BR-05 to BR-13 | `debit_notes.py`, `tax.py`, `discount.py` |
| Irene Ajay K | 2462329 | Selection, cash limit, execution, batching, reports | BR-14 to BR-18, BR-21, BR-22 | `planner.py`, `execution.py`, `batching.py`, `reports.py` |

`models.py` is shared by Gudisa and Hridyalakshmi, and changes to it are agreed by all three.

## Business rules

| ID | Rule |
|---|---|
| BR-01 | A vendor hold (KYC expired, dispute) excludes all its invoices. An invoice hold excludes that invoice. |
| BR-02 | A hold placed after the proposal but before execution removes the invoice at execution. |
| BR-03 | Due date = later of invoice date and goods receipt date, plus credit days. |
| BR-04 | MSME due date = earlier of the agreed due date and acceptance date + 45 days. |
| BR-05 | An unlinked debit note applies to the vendor's oldest open invoice. |
| BR-06 | Any debit note amount above the invoice carries forward. |
| BR-07 | TDS = section rate × taxable value, excluding GST. |
| BR-08 | Static discount: 2/10 net 30 gives 2% if paid within 10 days of invoice date. |
| BR-09 | Dynamic discount for opted-in vendors: APR × days early / 365, APR 18% by default. |
| BR-10 | A dynamic discount below 0.25% is not taken; above 3% it is capped at 3%. |
| BR-11 | A discount is taken only if its annualised return is greater than the cost of funds. |
| BR-12 | Discount is computed on taxable value only. GST is payable in full. |
| BR-13 | Net payable = invoice amount − TDS − debit notes − discount. |
| BR-14 | Select invoices due on or before run date + 7 days, and any with a profitable discount. |
| BR-15 | Total paid in a run must not exceed the daily cash cap. |
| BR-16 | Priority: MSME overdue, statutory or critical vendors, other overdue (most days first), discount invoices (highest APR first), not yet due. |
| BR-17 | Partial payment only for non-MSME invoices above ₹10 lakh, when the cap would be breached. |
| BR-18 | A partial payment is at least 25% of the invoice and gets no discount. |
| BR-19 | Late MSME payments accrue interest at 3 × RBI bank rate, compounded monthly from the due date. |
| BR-20 | MSME interest is a separate liability and does not change the TDS base. |
| BR-21 | One payment instruction per vendor per run. |
| BR-22 | ₹2,00,000 or more goes by RTGS, otherwise NEFT. |

Order of application: holds, due date, debit notes, TDS, discount, prioritisation, partial payment, batching.

**Why GST is excluded from the discount base:** GST is tax charged on the supply and owed to the government, so it stays payable in full. Only the taxable value is discounted.

**Example:** taxable ₹1,00,000 + GST ₹18,000, with 2% TDS and a 2% discount, gives 1,18,000 − 2,000 − 2,000 = **₹1,14,000**.

## Assumptions (to be confirmed)

- MSME acceptance date is the goods receipt date.
- Days early = due date − run date. If both discounts apply, the larger one is taken.
- Static annualised return = rate × 365 / days early; dynamic = the APR.
- Statutory or critical vendors are marked by a flag in the vendor file.
- Ties are broken by due date, then invoice id. Smaller invoices can fill leftover cap.
- The ₹10 lakh limit is on the gross amount.
- A part month of interest is charged as monthly rate × days / 30.
- Money is rounded to the paisa, half up.
- Cap freed by a late hold is not reused.
- Debit notes do not reduce the TDS or discount base.

## Project structure

    apengine/       engine code
    tests/          pytest tests
    pyproject.toml  test settings

## How to run the tests

    pip install pytest
    python -m pytest -q



## Current status

- Done (first draft, with tests): data models, debit notes, TDS, discounts, net payable, selection, priority, cash cap, partial payment, execution, batching and reports.
- To do: file loading, holds before the proposal, due dates, MSME interest calculation and command file handling.
- To integrate: connect the above to the planner, mark used debit notes and carry part-paid balances into the next run.
- Sample data and expected outputs are due in Week 2, so input and output formats are not final.
