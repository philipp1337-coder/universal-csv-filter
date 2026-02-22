import pandas as pd
import os


def filter_csv_tool():
    print("--- General CSV Filter Tool ---")

    input_path = input("Enter the full path to your CSV/TSV file: ").strip('"')
    if not os.path.exists(input_path):
        print("Error: File not found!\n"
              "Please try again")
        return

    sep = input("Enter separator (e.g., ',' for CSV or '\\t' for TSV): ")
    filter_col = input("Enter the column name to filter by: ")
    filter_value = input(f"Enter the value to search for in '{filter_col}': ")
    output_name = input("Enter name for the output file (e.g., filtered_data.csv.gz): ")

    output_path = os.path.join(os.path.dirname(input_path), output_name)
    chunksize = 100_000
    is_first_chunk = True

    try:
        for chunk in pd.read_csv(input_path, sep=sep, chunksize=chunksize, low_memory=False):

            # Filtern: Sucht den Wert in der gewählten Spalte
            filtered_df = chunk[chunk[filter_col].astype(str).str.contains(filter_value, na=False, case=False)]

            if not filtered_df.empty:
                filtered_df.to_csv(
                    output_path,
                    mode='a',
                    index=False,
                    header=is_first_chunk,
                    compression='gzip' if output_name.endswith('.gz') else None
                )
                is_first_chunk = False

        print(f"\nDone! Filtered file saved at: {output_path}")

    except Exception as e:
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    filter_csv_tool()