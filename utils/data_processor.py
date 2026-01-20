import pandas as pd
import re

# -------------------------------------------------
# 1. Read raw sales data (handle encoding issues)
# -------------------------------------------------
def read_sales_data(filename):
    encodings = ["utf-8", "latin-1", "cp1252"]

    for enc in encodings:
        try:
            with open(filename, "r", encoding=enc) as file:
                lines = file.readlines()

            # Skip header and remove empty lines
            return [line.strip() for line in lines[1:] if line.strip()]

        except UnicodeDecodeError:
            continue

        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return []

    print("Error: Unable to read file using supported encodings.")
    return []

# -------------------------------------------------
# 2. Parse raw lines into clean transactions
# -------------------------------------------------
def parse_transactions(raw_lines):
    parsed_records = []

    for line in raw_lines:
        fields = line.split("|")

        # Skip rows with incorrect number of fields
        if len(fields) != 8:
            continue

        (
            transaction_id,
            date,
            product_id,
            product_name,
            quantity,
            unit_price,
            customer_id,
            region
        ) = fields

        # Handle commas in ProductName
        product_name = product_name.replace(",", " ")

        # Clean numeric fields
        quantity = quantity.replace(",", "")
        unit_price = unit_price.replace(",", "")

        try:
            quantity = int(quantity)
            unit_price = float(unit_price)
        except ValueError:
            continue

        parsed_records.append({
            "TransactionID": transaction_id,
            "Date": date,
            "ProductID": product_id,
            "ProductName": product_name,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "CustomerID": customer_id,
            "Region": region,
            "Amount": quantity * unit_price
        })

    return parsed_records


# -------------------------------------------------
# MAIN EXECUTION
# -------------------------------------------------
if __name__ == "__main__":
    raw_data = read_sales_data("data/sales_data.txt")
    parsed_data = parse_transactions(raw_data)

    df = pd.DataFrame(parsed_data)

    # -----------------------------
    # Sales per Region
    # -----------------------------
    region_sales = (
        df.groupby("Region")
          .agg(TotalSales=("Amount", "sum"),
               TransactionCount=("TransactionID", "count"))
          .reset_index()
    )
    total_sales_all = region_sales["TotalSales"].sum()
    region_sales["SalesPercent"] = (region_sales["TotalSales"] / total_sales_all) * 100
    region_sales = region_sales.sort_values("TotalSales", ascending=False)

    print("Sales per Region:")
    print(region_sales)
    print("\n")

    # -----------------------------
    # Aggregate by Product Name
    # -----------------------------
    product_summary = (
        df.groupby("ProductName")
          .agg(TotalQuantity=("Quantity", "sum"),
               TotalRevenue=("Amount", "sum"))
          .reset_index()
          .sort_values("TotalQuantity", ascending=False)
    )

    print("Product Summary:")
    print(product_summary)
    print("\n")

    # -----------------------------
    # Top N Products (example top 5)
    # -----------------------------
    top_products = product_summary.head(5)
    print("Top 5 Products:")
    print(top_products)
    print("\n")

    # -----------------------------
    # Customer Spend Summary
    # -----------------------------
    customer_summary = (
        df.groupby("CustomerID")
          .agg(TotalSpent=("Amount", "sum"),
               PurchaseCount=("TransactionID", "count"),
               AvgOrderValue=("Amount", "mean"),
               UniqueProducts=("ProductName", "nunique"))
          .reset_index()
          .sort_values("TotalSpent", ascending=False)
    )

    print("Customer Summary:")
    print(customer_summary)
    print("\n")

    # -----------------------------
    # Daily Sales Summary
    # -----------------------------
    df["Date"] = pd.to_datetime(df["Date"])
    daily_summary = (
        df.groupby("Date")
          .agg(DailyRevenue=("Amount", "sum"),
               DailyTransactions=("TransactionID", "count"),
               UniqueCustomers=("CustomerID", "nunique"))
          .reset_index()
          .sort_values("Date")
    )

    print("Daily Summary:")
    print(daily_summary)
    print("\n")

    # -----------------------------
    # Products below threshold quantity
    # -----------------------------
    threshold = 10  # set your threshold here
    low_quantity_products = (
        product_summary[product_summary["TotalQuantity"] < threshold]
        .sort_values("TotalQuantity", ascending=True)
    )

    print(f"Products with TotalQuantity < {threshold}:")
    print(low_quantity_products)
