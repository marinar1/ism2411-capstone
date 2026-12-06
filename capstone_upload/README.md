# ISM2411 Capstone — Shipping & Delivery Analysis

[![Capstone video](https://img.youtube.com/vi/VIDEO_ID/0.jpg)](https://www.youtube.com/watch?v=VIDEO_ID)

## How to run it
1. Install Python 3, then install the packages: `python3 -m pip install pandas matplotlib`
2. Download this repo and open a terminal in the folder that holds `capstone_marina.py`.
3. Run: `python3 capstone_marina.py`
4. The 4 charts are saved in `charts/` and the cleaned data in `data/clean_data.csv`.

## About
**Marina Rodriguez Teixeira** · ISM2411 Python for Business · USF Muma College of Business · December 2026

Which freight carrier keeps its promises, and what do late deliveries cost? I cleaned 5,000 shipment records (duplicates, bad dates, money stored as text, carrier-name typos, impossible values) and answered four business questions with pandas and matplotlib.

## Business questions and key findings
1. **Which shipping company is the most reliable?** Coastal Express delivers 92.6% of shipments on time; Gulf Parcel only 61.8%.
2. **Are more expensive carriers actually better, or can businesses save money with cheaper ones?** On the price list, cheaper means less reliable. But after on-time refunds, Swift Line Freight costs only $55.14 per shipment, just $4.73 more than Gulf Parcel, and is on time 83.6% of the time.
3. **Which warehouse has the most delivery problems?** Dallas: 26.2% of its shipments arrive late, rising to 39.7% in December.
4. **How much money does the company lose or get back because of delivery problems?** It got $21,169.87 back in refunds but lost $36,711.77 on late shipments that were never refunded (Gulf Parcel and Blue Route Logistics give no refunds).

**Recommendation:** move Gulf Parcel's shipments to Swift Line Freight, use Coastal Express for urgent orders, and review the Dallas warehouse's year-end operations.

## Files
- `capstone_marina.py` — the full analysis: load, clean, analyze, chart
- `data/capstone_shipments (1).csv` — raw dataset
- `data/clean_data.csv` — cleaned dataset (created by the script)
- `charts/` — one PNG chart per business question
- `Capstone_Report_Marina_Rodriguez_Teixeira.pdf` — 2-page written report

## AI disclosure
I used Claude (AI) to help write and fix the Python code, plan the data-cleaning steps, and draft the report, this README and my video script. I chose the business questions and ran the analysis on my own computer.
