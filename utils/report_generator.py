from collections import defaultdict
from datetime import datetime
import os


def generate_sales_report(
    input_file='output/sales_clean.psv',
    output_file='output/sales_report.txt'
):
    if not os.path.exists(input_file):
        raise FileNotFoundError(f"{input_file} not found")

    transactions = []

    with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
        lines = [line.strip() for line in f if line.strip()]

    if len(lines) <= 1:
        raise ValueError("No data rows found in file")

    header = lines[0].split('|')
    rows = lines[1:]

    for row in rows:
        fields = row.split('|')
        record = dict(zip(header, fields))

        # Ignore records where Region is missing or empty
        if not record.get("Region") or not record["Region"].strip():
            continue

        record['Quantity'] = int(record['Quantity'])
        record['UnitPrice'] = float(record['UnitPrice'])
        record['SalesAmount'] = record['Quantity'] * record['UnitPrice']
        record['API_Match'] = record.get('API_Match', 'False') == 'True'

        transactions.append(record)

    total_records = len(transactions)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def money(x):
        return f"₹{x:,.2f}"

    total_revenue = sum(t['SalesAmount'] for t in transactions)
    avg_order_value = total_revenue / total_records if total_records else 0
    dates = sorted(t['Date'] for t in transactions)
    date_range = f"{dates[0]} to {dates[-1]}"

    region_sales = defaultdict(float)
    region_count = defaultdict(int)

    for t in transactions:
        region_sales[t['Region']] += t['SalesAmount']
        region_count[t['Region']] += 1

    region_summary = sorted(region_sales.items(), key=lambda x: x[1], reverse=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("=" * 60 + "\n")
        f.write("           SALES ANALYTICS REPORT\n")
        f.write(f"     Generated: {now}\n")
        f.write(f"     Records Processed: {total_records}\n")
        f.write("=" * 60 + "\n\n")

        f.write("OVERALL SUMMARY\n")
        f.write("-" * 60 + "\n")
        f.write(f"Total Revenue:        {money(total_revenue)}\n")
        f.write(f"Total Transactions:   {total_records}\n")
        f.write(f"Average Order Value:  {money(avg_order_value)}\n")
        f.write(f"Date Range:           {date_range}\n\n")

        f.write("REGION-WISE PERFORMANCE\n")
        f.write("-" * 60 + "\n")
        f.write("Region     Sales              % Total   Transactions\n")
        for r, s in region_summary:
            pct = (s / total_revenue) * 100
            f.write(f"{r:<10} {money(s):<18} {pct:>7.2f}%      {region_count[r]}\n")

    print(f"✅ Report successfully created: {os.path.abspath(output_file)}")


# ✅ IMPORTANT: FUNCTION CALL
if __name__ == "__main__":
    generate_sales_report()
