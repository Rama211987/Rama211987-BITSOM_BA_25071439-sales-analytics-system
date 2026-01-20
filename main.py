import os
from utils.file_handler import read_sales_data, parse_transactions, validate_and_filter
from utils.report_generator import generate_sales_report
import pandas as pd


def main():
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_FILE = os.path.join(BASE_DIR, "data", "sales_data.txt")
    OUTPUT_FILE = os.path.join(BASE_DIR, "output", "sales_clean.psv")

    raw_data = read_sales_data(DATA_FILE)
    parsed_data = parse_transactions(raw_data)

    valid_transactions, invalid_count, summary = validate_and_filter(parsed_data)

    df = pd.DataFrame(valid_transactions)
    df.to_csv(OUTPUT_FILE, sep="|", index=False)

    generate_sales_report(
        input_file=OUTPUT_FILE,
        output_file=os.path.join(BASE_DIR, "output", "sales_report.txt")
    )

    print("Pipeline Completed Successfully!")


if __name__ == "__main__":
    main()
