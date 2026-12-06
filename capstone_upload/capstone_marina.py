"""
ISM2411 Capstone — Shipping & Delivery Analysis
Author: Marina Rodriguez Teixeira
Date:   December 6, 2026

Business Questions:
  1. Which shipping company is the most reliable?
  2. Are more expensive shipping companies actually better, or can
     businesses save money by choosing cheaper ones?
  3. Which warehouse has the most delivery problems?
  4. How much money does the company lose or get back because of
     delivery problems?

AI Disclosure: I used Claude (AI) to help write and fix the Python code,
plan the data-cleaning steps, and draft the report, README and video script.
"""

import os
import difflib
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("charts", exist_ok=True)   # make sure the charts folder exists
pd.set_option("display.max_columns", None)   # show every column when printing
pd.set_option("display.width", 200)

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_shipments (1).csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print("\nMissing values per column:")
print(df.isnull().sum())
print("\nStats for number columns:")
print(df.describe())
print("\nDuplicate rows:", df.duplicated().sum())

# Show the values in every text column, to spot typos and bad dates
for col in df.columns:
    if not pd.api.types.is_numeric_dtype(df[col]):
        print(f"\n--- {col}: {df[col].nunique()} different values ---")
        print(df[col].value_counts(dropna=False).head(15))

# ── DATA QUALITY ISSUES I FOUND (M13) ─────────────────────────
# 1. Column names: have spaces and capital letters ("Ship Date",
#    "Freight Cost"), so I will change them to lowercase_with_underscores.
# 2. Dates: "Ship Date" is text (str), not a date. It has 422 different
#    values, more than the 365 days in a year. Some dates are typed another
#    way (01/11/2025, January 6 2025), some are junk or impossible (TBD,
#    unknown, pending, 00/00/0000, 2025-02-30, 2025-13-01), and 19 are blank.
# 3. Money stored as text: "Order Value" and "Freight Cost" are str because
#    of "$" and "," (like "$1,088.60"), so pandas can't do math with them.
# 4. Negative amounts: "Freight Cost" has negative values (like "-$45.00").
#    The dataset card says these are refunds from the on-time guarantee.
# 5. Category typos: "Carrier" should have 4 carriers but has 26 versions:
#    wrong capitals (GULF PARCEL), extra spaces (" Swift Line Freight",
#    "gulf  parcel") and misspellings (Costal Express).
# 6. Blank cells: "Warehouse" has 126 blanks (text column) and "Actual Days"
#    has 99 blanks (number column; the card says blank = not recorded).
# 7. Duplicate rows: 40 exact duplicate rows (the same shipment twice).
# 8. Impossible values: "Units" has a max of 9999 while 75% of shipments
#    have 105 or fewer, so 9999 is a placeholder. "Units" also has a min of
#    0, and a shipment with 0 units makes no sense.

# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.
print("\n========== CLEANING ==========")

# Standardize column names: "Ship Date" -> "ship_date"
# Reason: lowercase names with underscores are easier to type and avoid typos
df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

# Remove exact duplicate rows
# Reason: the same shipment listed twice would double-count its freight
# cost and its late delivery
before = len(df)
df = df.drop_duplicates()
print(f"Removed {before - len(df)} duplicate rows")

# Parse ship_date. format="mixed" also reads dates typed another way
# (like 01/11/2025 or January 6 2025). Junk ("TBD", "pending"), impossible
# dates (2025-02-30, 2025-13-01) and blanks become NaT (empty date).
# Reason: I KEEP the rows with no date. Their carrier, cost and delivery
# days are real, so they still count for my carrier and warehouse questions.
# They are only left out when I look at months.
df["ship_date"] = pd.to_datetime(df["ship_date"], format="mixed", errors="coerce")
print("Ship dates that could not be read (NaT):", df["ship_date"].isna().sum())

# Fix money columns: remove "$" and ",", then convert to numbers
# Reason: "$1,088.60" is text, so pandas can't add or average it
for col in ["order_value", "freight_cost"]:
    df[col] = df[col].str.replace("$", "", regex=False).str.replace(",", "", regex=False)
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Negative freight_cost = a refund from the carrier's on-time guarantee
# Reason: I KEEP these rows. A refund is real money coming back to the
# company, and question 4 is about exactly this money.
df["refunded"] = df["freight_cost"] < 0
print("Shipments with a freight refund:", df["refunded"].sum())

# Fix carrier typos, step 1: remove extra spaces and fix capitals
# Reason: "gulf  parcel", "GULF PARCEL" and "Gulf Parcel" are the same
# company and must be counted together
df["carrier"] = (df["carrier"].str.strip()
                 .str.replace(r"\s+", " ", regex=True)
                 .str.title())

# Fix carrier typos, step 2: misspellings that are still left
# (like "Costal Express"). Each one is matched to the closest real name.
# Reason: there are only 4 real carriers in this company
real_carriers = ["Swift Line Freight", "Blue Route Logistics",
                 "Gulf Parcel", "Coastal Express"]
fixes = {}
for name in df["carrier"].dropna().unique():
    if name not in real_carriers:
        match = difflib.get_close_matches(name, real_carriers, n=1, cutoff=0.6)
        if match:
            fixes[name] = match[0]
df["carrier"] = df["carrier"].replace(fixes)
print("Carrier misspellings fixed:", fixes)
print("Carriers after cleaning:")
print(df["carrier"].value_counts())

# Fill blank warehouse with "Unknown"
# Reason: the shipment still happened and its carrier data is useful, so I
# keep it. "Unknown" is left out only of the warehouse comparison (Q3).
df["warehouse"] = df["warehouse"].str.strip().str.title().fillna("Unknown")

# Leave blank actual_days empty (do NOT fill them)
# Reason: the card says blank = "not recorded". Filling with an average
# would invent delivery times, so these rows are only left out of the
# on-time calculations.
print("Shipments with no recorded delivery time:", df["actual_days"].isna().sum())

# Remove impossible values that describe() revealed
# Reason: 9999 units is a placeholder someone typed (75% of shipments have
# 105 units or fewer), and a shipment with 0 units makes no sense
before = len(df)
df = df[(df["units"] != 9999) & (df["units"] > 0)]
print(f"Removed {before - len(df)} rows with impossible units (0 or 9999)")

print("Clean shape:", df.shape)

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["delivered"] = df["actual_days"].notna()             # delivery time was recorded
df["late"] = df["actual_days"] > df["promised_days"]    # took longer than promised
df["days_late"] = (df["actual_days"] - df["promised_days"]).clip(lower=0)
df["month"] = df["ship_date"].dt.month
df["effective_cost"] = df["freight_cost"].clip(lower=0)  # what we really pay: refunded = $0
delivered = df[df["delivered"]]                         # only shipments we can judge

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\n========== SUMMARY ==========")
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nShipments per carrier:")
print(df["carrier"].value_counts())
print("\nShipments per warehouse:")
print(df["warehouse"].value_counts())
print(f"\nOverall late rate: {delivered['late'].mean() * 100:.1f}% "
      f"of {len(delivered)} shipments with a recorded delivery time")

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Q1: Which shipping company is the most reliable?
# Reliable = delivered within the promised days (on-time rate)
q1 = delivered.groupby("carrier").agg(
    shipments=("late", "size"),
    late_shipments=("late", "sum"),
)
q1["on_time_pct"] = (1 - q1["late_shipments"] / q1["shipments"]) * 100
q1["avg_days_late_when_late"] = (delivered[delivered["late"]]
                                 .groupby("carrier")["days_late"].mean())
q1 = q1.sort_values("on_time_pct", ascending=False)
print("\n========== Q1: Most reliable carrier ==========")
print(q1.round(1))

plt.figure(figsize=(8, 5))
plt.barh(q1.index, q1["on_time_pct"], color="#2B6CB0")
plt.gca().invert_yaxis()                                # best carrier on top
for i, value in enumerate(q1["on_time_pct"]):
    plt.text(value + 1, i, f"{value:.1f}%", va="center")
plt.title("On-Time Delivery Rate by Carrier")
plt.xlabel("Shipments delivered on time (%)")
plt.ylabel("Carrier")
plt.xlim(0, 100)
plt.tight_layout()
plt.savefig("charts/q1_on_time_by_carrier.png", dpi=150, bbox_inches="tight")
plt.close()

best, worst = q1.index[0], q1.index[-1]
print(f"Result: {best} is the most reliable carrier, delivering "
      f"{q1.loc[best, 'on_time_pct']:.1f}% of shipments on time, vs only "
      f"{q1.loc[worst, 'on_time_pct']:.1f}% for {worst}.")
# Finding: Coastal Express is the most reliable carrier, delivering 92.6% of
# shipments on time, while Gulf Parcel delivers only 61.8% on time, so almost
# 4 in 10 Gulf Parcel shipments (454 shipments) arrive late.

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Q2: Are more expensive carriers actually better, or can businesses save
# money by choosing cheaper ones?
# Price = average freight charged per shipment (refunds left out, so this is
# the normal price). Effective cost = the average after refunds (a refunded
# shipment costs $0). Quality = on-time rate from Q1.
charged = df[df["freight_cost"] > 0]
q2 = pd.DataFrame({
    "avg_freight_cost": charged.groupby("carrier")["freight_cost"].mean(),
    "effective_cost": df.groupby("carrier")["effective_cost"].mean(),
    "freight_pct_of_order": (charged.groupby("carrier")["freight_cost"].sum()
                             / charged.groupby("carrier")["order_value"].sum() * 100),
    "on_time_pct": q1["on_time_pct"],
}).sort_values("avg_freight_cost")
print("\n========== Q2: Price vs reliability ==========")
print(q2.round(1))

plt.figure(figsize=(8, 5))
plt.scatter(q2["avg_freight_cost"], q2["on_time_pct"], s=150, color="#38A169")
for name, row in q2.iterrows():
    plt.annotate(name, (row["avg_freight_cost"], row["on_time_pct"]),
                 textcoords="offset points", xytext=(8, 6))
plt.margins(x=0.3, y=0.2)
plt.title("Freight Price vs On-Time Rate by Carrier")
plt.xlabel("Average freight cost per shipment ($)")
plt.ylabel("Shipments delivered on time (%)")
plt.tight_layout()
plt.savefig("charts/q2_price_vs_on_time.png", dpi=150, bbox_inches="tight")
plt.close()

cheap, pricey = q2.index[0], q2.index[-1]
print(f"Result: the cheapest carrier, {cheap}, charges "
      f"${q2.loc[cheap, 'avg_freight_cost']:.2f} per shipment and is on time "
      f"{q2.loc[cheap, 'on_time_pct']:.1f}% of the time. The most expensive, "
      f"{pricey}, charges ${q2.loc[pricey, 'avg_freight_cost']:.2f} and is on time "
      f"{q2.loc[pricey, 'on_time_pct']:.1f}% of the time.")
print("Result: real cost per shipment after refunds:",
      q2["effective_cost"].sort_values().round(2).to_dict())
# Finding: price and reliability go together on the price list: Gulf Parcel
# is the cheapest ($50.41 per shipment) but the least reliable (61.8% on
# time), and Coastal Express is the most expensive ($89.08) and the most
# reliable (92.6%). But after refunds, Swift Line Freight really costs only
# $55.14 per shipment, just $4.73 more than Gulf Parcel, while delivering
# 83.6% on time. The cheapest carrier is not the best deal.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# Q3: Which warehouse has the most delivery problems?
# Problem = late delivery. Shipments with an "Unknown" warehouse are left out.
wh = delivered[delivered["warehouse"] != "Unknown"]
q3 = wh.groupby("warehouse").agg(
    shipments=("late", "size"),
    late_shipments=("late", "sum"),
)
q3["late_pct"] = q3["late_shipments"] / q3["shipments"] * 100
q3 = q3.sort_values("late_pct", ascending=False)
print("\n========== Q3: Warehouse delivery problems ==========")
print(q3.round(1))

plt.figure(figsize=(8, 5))
plt.bar(q3.index, q3["late_pct"], color="#4A90C2")
for i, value in enumerate(q3["late_pct"]):
    plt.text(i, value + 0.5, f"{value:.1f}%", ha="center")
plt.title("Late Delivery Rate by Warehouse")
plt.xlabel("Warehouse")
plt.ylabel("Shipments delivered late (%)")
plt.ylim(0, q3["late_pct"].max() * 1.2)
plt.tight_layout()
plt.savefig("charts/q3_late_by_warehouse.png", dpi=150, bbox_inches="tight")
plt.close()

worst_wh = q3.index[0]
worst_months = (wh[wh["warehouse"] == worst_wh].dropna(subset=["month"])
                .groupby("month")["late"].mean() * 100)
worst_month = int(worst_months.idxmax())
month_name = pd.Timestamp(2025, worst_month, 1).month_name()
print(f"Result: {worst_wh} has the highest late rate "
      f"({q3.loc[worst_wh, 'late_pct']:.1f}%, {int(q3.loc[worst_wh, 'late_shipments'])} "
      f"late shipments). Its worst month was {month_name} "
      f"({worst_months.max():.1f}% late).")
# Finding: Dallas has the most delivery problems: 26.2% of its shipments
# arrive late (301 shipments), compared with 17.7% for Atlanta. Its worst
# month was December, when 39.7% of its shipments were late.

# ── 8. BUSINESS QUESTION 4 ────────────────────────────────────
# Q4: How much money does the company lose or get back because of
# delivery problems?
# Money back = refunds from the on-time guarantee (negative freight_cost)
# Money lost = freight paid in full on late shipments that were NOT refunded
refunds = df[df["refunded"]].groupby("carrier")["freight_cost"].sum().abs()
late_no_refund = delivered[delivered["late"] & ~delivered["refunded"]]
paid_for_late = late_no_refund.groupby("carrier")["freight_cost"].sum()
q4 = pd.DataFrame({"money_back": refunds, "money_lost": paid_for_late}).fillna(0)
q4 = q4.sort_values("money_lost", ascending=False)
print("\n========== Q4: Money lost and refunded ==========")
print(q4.round(2))

late_total = int(delivered["late"].sum())
late_refunded = int((delivered["late"] & delivered["refunded"]).sum())
print(f"Late shipments: {late_total}, of which {late_refunded} "
      f"({late_refunded / late_total * 100:.1f}%) were refunded")

x = range(len(q4))
plt.figure(figsize=(9, 5))
plt.bar([i - 0.2 for i in x], q4["money_back"], width=0.4,
        color="#48BB78", label="Refunded (money back)")
plt.bar([i + 0.2 for i in x], q4["money_lost"], width=0.4,
        color="#2B6CB0", label="Paid for late shipments, no refund (money lost)")
plt.xticks(list(x), q4.index)
plt.title("Freight Refunded vs Freight Paid on Late Shipments, by Carrier")
plt.xlabel("Carrier")
plt.ylabel("Freight cost ($)")
plt.legend()
plt.tight_layout()
plt.savefig("charts/q4_money_lost_vs_refunded.png", dpi=150, bbox_inches="tight")
plt.close()

print(f"Result: the company got ${q4['money_back'].sum():,.2f} back in refunds, "
      f"but paid ${q4['money_lost'].sum():,.2f} in full for late shipments that "
      f"were never refunded. {q4.index[0]} accounts for the most money lost "
      f"(${q4['money_lost'].iloc[0]:,.2f}).")
# Finding: the company got $21,169.87 back in on-time-guarantee refunds, but
# lost $36,711.77 in freight paid on late shipments that were never refunded.
# All of that lost money came from Gulf Parcel ($22,101.36) and Blue Route
# Logistics ($14,610.41), which gave no refunds at all, while Coastal Express
# and Swift Line Freight refunded every late shipment.

# ── 9. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")
print("Charts saved in the charts folder.")