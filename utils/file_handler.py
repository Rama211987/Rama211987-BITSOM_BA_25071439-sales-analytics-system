import re
import os

# -------------------------------------------------
# 1. Read raw sales data (handle encoding issues)
# -------------------------------------------------
def read_sales_data(filename):
    """
    Reads sales data from file handling encoding issues

    Returns: list of raw lines (strings)
    """

    encodings = ["utf-8", "latin-1", "cp1252"]

    for enc in encodings:
        try:
            with open(filename, "r", encoding=enc) as file:
                lines = file.readlines()

            # Skip header and remove empty lines
            return [
                line.strip()
                for line in lines[1:]
                if line.strip()
            ]

        except UnicodeDecodeError:
            continue

        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return []

    print("Error: Unable to read file with supported encodings.")
    return []


# -------------------------------------------------
# 2. Parse raw lines into clean transactions
# -------------------------------------------------
def parse_transactions(raw_lines):
    """
    Parses raw lines into clean list of dictionaries
    """

    parsed_records = []

    for line in raw_lines:
        fields = line.split("|")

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

        product_name = product_name.replace(",", " ")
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
            "Region": region
        })

    return parsed_records


# -------------------------------------------------
# 3. Validate and filter transactions
# -------------------------------------------------
def validate_and_filter(transactions, region=None, min_amount=None, max_amount=None):
    """
    Validates transactions and applies optional filters
    """

    required_fields = {
        "TransactionID", "Date", "ProductID", "ProductName",
        "Quantity", "UnitPrice", "CustomerID", "Region"
    }

    total_input = len(transactions)
    invalid_count = 0
    valid_transactions = []

    for txn in transactions:

        if not required_fields.issubset(txn.keys()):
            invalid_count += 1
            continue

        if not (
            txn["TransactionID"].startswith("T") and
            txn["ProductID"].startswith("P") and
            txn["CustomerID"].startswith("C")
        ):
            invalid_count += 1
            continue

        if txn["Quantity"] <= 0 or txn["UnitPrice"] <= 0:
            invalid_count += 1
            continue

        txn["Amount"] = txn["Quantity"] * txn["UnitPrice"]
        valid_transactions.append(txn)

    regions = sorted({txn["Region"] for txn in valid_transactions})
    print("Available regions:", ", ".join(regions))

    amounts = [txn["Amount"] for txn in valid_transactions]
    if amounts:
        print(f"Transaction amount range: {min(amounts)} - {max(amounts)}")

    filtered_by_region = 0
    if region:
        before = len(valid_transactions)
        valid_transactions = [
            txn for txn in valid_transactions
            if txn["Region"] == region
        ]
        filtered_by_region = before - len(valid_transactions)
        print(f"Records after region filter: {len(valid_transactions)}")

    filtered_by_amount = 0
    if min_amount is not None or max_amount is not None:
        before = len(valid_transactions)

        if min_amount is not None:
            valid_transactions = [
                txn for txn in valid_transactions
                if txn["Amount"] >= min_amount
            ]

        if max_amount is not None:
            valid_transactions = [
                txn for txn in valid_transactions
                if txn["Amount"] <= max_amount
            ]

        filtered_by_amount = before - len(valid_transactions)
        print(f"Records after amount filter: {len(valid_transactions)}")

    filter_summary = {
        "total_input": total_input,
        "invalid": invalid_count,
        "filtered_by_region": filtered_by_region,
        "filtered_by_amount": filtered_by_amount,
        "final_count": len(valid_transactions)
    }

    return valid_transactions, invalid_count, filter_summary


# -------------------------------------------------
# MAIN EXECUTION
# -------------------------------------------------
if __name__ == "__main__":
    raw_data = read_sales_data("data/sales_data.txt")
    parsed_data = parse_transactions(raw_data)
    valid_data, invalid_count, summary = validate_and_filter(parsed_data)

    print("\nSummary:", summary)
