import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import os

def select_input_file():
    filepath = filedialog.askopenfilename(
        title="Select CSV/TSV File",
        filetypes=(("CSV/TSV Files", "*.csv *.tsv *.txt"), ("All Files", "*.*"))
    )
    if filepath:
        entry_input.delete(0, tk.END)
        entry_input.insert(0, filepath)

def select_output_file():
    filepath = filedialog.asksaveasfilename(
        title="Select Save Location",
        defaultextension=".csv",
        filetypes=(("CSV Files", "*.csv"), ("GZIP Files", "*.csv.gz"), ("ZIP Files", "*.csv.zip"), ("All Files", "*.*"))
    )
    if filepath:
        entry_output.delete(0, tk.END)
        entry_output.insert(0, filepath)

def toggle_overwrite():
    if overwrite_var.get():
        entry_output.config(state='disabled')
        btn_output.config(state='disabled')
        combo_compression.config(state='disabled')
    else:
        entry_output.config(state='normal')
        btn_output.config(state='normal')
        combo_compression.config(state='readonly')

def start_filtering():
    input_path = entry_input.get().strip()
    sep = entry_sep.get()
    # Support for multiple columns (split by comma)
    filter_cols = [c.strip() for c in entry_col.get().split(",") if c.strip()]
    filter_value = entry_val.get()
    filter_method = combo_method.get()
    overwrite = overwrite_var.get()
    output_path = entry_output.get().strip()
    compression_choice = combo_compression.get()

    try:
        chunksize = int(entry_chunk.get().strip())
        if chunksize <= 0: raise ValueError
    except ValueError:
        messagebox.showerror("Error", "Chunksize must be a valid positive number!")
        return

    if not os.path.exists(input_path):
        messagebox.showerror("Error", "Input file not found!")
        return
    if not filter_cols:
        messagebox.showerror("Error", "Please provide at least one column name!")
        return
    if filter_method not in ["Is empty", "Is not empty"] and not filter_value:
        messagebox.showerror("Error", "Please provide a filter value!")
        return

    compression_type = None
    if overwrite:
        final_output_path = input_path
        working_output_path = input_path + ".tmp"
        if input_path.endswith('.gz'): compression_type = 'gzip'
        elif input_path.endswith('.zip'): compression_type = 'zip'
    else:
        if not output_path:
            messagebox.showerror("Error", "Please select an output path or check 'Overwrite'!")
            return
        final_output_path = output_path
        working_output_path = output_path
        if compression_choice == "gzip (.gz)": compression_type = 'gzip'
        elif compression_choice == "zip (.zip)": compression_type = 'zip'

    is_first_chunk = True

    try:
        btn_start.config(state='disabled')
        root.update()

        for chunk in pd.read_csv(input_path, sep=sep, chunksize=chunksize, low_memory=False):
            # Verify columns exist
            valid_cols = [c for c in filter_cols if c in chunk.columns]
            if not valid_cols:
                raise ValueError(f"None of the columns {filter_cols} were found in the file!")

            # Filtering logic across multiple columns (OR-Logic: keeps row if ANY column matches)
            mask = None
            for col in valid_cols:
                if filter_method == "Is empty":
                    current_mask = chunk[col].isna()
                elif filter_method == "Is not empty":
                    current_mask = chunk[col].notna()
                else:
                    col_str = chunk[col].astype(str)
                    if filter_method == "Contains (Ignore Case)":
                        current_mask = col_str.str.contains(filter_value, na=False, case=False)
                    elif filter_method == "Is exactly":
                        current_mask = (col_str == filter_value)
                    elif filter_method == "Starts with":
                        current_mask = col_str.str.startswith(filter_value, na=False)
                
                mask = current_mask if mask is None else (mask | current_mask)

            filtered_df = chunk[mask]

            if not filtered_df.empty:
                filtered_df.to_csv(
                    working_output_path,
                    mode='a',
                    index=False,
                    header=is_first_chunk,
                    compression=compression_type
                )
                is_first_chunk = False

        if overwrite:
            if os.path.exists(working_output_path):
                os.replace(working_output_path, final_output_path)
            else:
                messagebox.showwarning("Warning", "No matching rows found. Original file remains unchanged.")
        
        if not is_first_chunk:
            messagebox.showinfo("Success", f"Processing complete!\nSaved to: {final_output_path}")
        else:
            messagebox.showwarning("Warning", "No rows matched your criteria. No file was created.")

    except Exception as e:
        messagebox.showerror("Error", f"An error occurred:\n{e}")
    finally:
        btn_start.config(state='normal')

# --- GUI Setup ---
root = tk.Tk()
root.title("Advanced CSV/TSV Filter Tool")
root.geometry("620x580")
root.configure(padx=15, pady=15)

style = ttk.Style()
style.theme_use("clam")

# --- 1. Input Frame ---
frame_in = ttk.LabelFrame(root, text=" 1. Input File ", padding=10)
frame_in.pack(fill="x", pady=5)
entry_input = ttk.Entry(frame_in)
entry_input.pack(side="left", fill="x", expand=True, padx=(0, 5))
ttk.Button(frame_in, text="Browse...", command=select_input_file).pack(side="right")

# --- 2. Filter Settings Frame ---
frame_filter = ttk.LabelFrame(root, text=" 2. Filter Settings ", padding=10)
frame_filter.pack(fill="x", pady=5)

ttk.Label(frame_filter, text="Separator (e.g. , or \\t):").grid(row=0, column=0, sticky="w", pady=2)
entry_sep = ttk.Entry(frame_filter, width=8)
entry_sep.insert(0, ",")
entry_sep.grid(row=0, column=1, sticky="w", pady=2, padx=5)

ttk.Label(frame_filter, text="Column(s) (e.g. City, Name):").grid(row=1, column=0, sticky="w", pady=2)
entry_col = ttk.Entry(frame_filter, width=40)
entry_col.grid(row=1, column=1, columnspan=2, sticky="w", pady=2, padx=5)

ttk.Label(frame_filter, text="Filter Type:").grid(row=2, column=0, sticky="w", pady=10)
combo_method = ttk.Combobox(frame_filter, values=["Contains (Ignore Case)", "Is exactly", "Starts with", "Is empty", "Is not empty"], state="readonly", width=25)
combo_method.current(0)
combo_method.grid(row=2, column=1, sticky="w", pady=10, padx=5)

ttk.Label(frame_filter, text="Value:").grid(row=3, column=0, sticky="w", pady=2)
entry_val = ttk.Entry(frame_filter, width=27)
entry_val.grid(row=3, column=1, sticky="w", pady=2, padx=5)

ttk.Label(frame_filter, text="Chunksize:").grid(row=4, column=0, sticky="w", pady=10)
entry_chunk = ttk.Entry(frame_filter, width=15)
entry_chunk.insert(0, "100000")
entry_chunk.grid(row=4, column=1, sticky="w", pady=10, padx=5)

# --- 3. Output Frame ---
frame_out = ttk.LabelFrame(root, text=" 3. Output & Compression ", padding=10)
frame_out.pack(fill="x", pady=5)

overwrite_var = tk.BooleanVar()
ttk.Checkbutton(frame_out, text="Overwrite original file", variable=overwrite_var, command=toggle_overwrite).pack(anchor="w", pady=(0, 10))

frame_out_path = ttk.Frame(frame_out)
frame_out_path.pack(fill="x")
entry_output = ttk.Entry(frame_out_path)
entry_output.pack(side="left", fill="x", expand=True, padx=(0, 5))
btn_output = ttk.Button(frame_out_path, text="Save as...", command=select_output_file)
btn_output.pack(side="right")

frame_comp = ttk.Frame(frame_out)
frame_comp.pack(fill="x", pady=(10, 0))
ttk.Label(frame_comp, text="Compression Format:").pack(side="left")
combo_compression = ttk.Combobox(frame_comp, values=["Normal (.csv)", "gzip (.gz)", "zip (.zip)"], state="readonly", width=15)
combo_compression.current(0)
combo_compression.pack(side="left", padx=5)

# --- Start Button ---
btn_start = tk.Button(root, text=" START PROCESSING", font=("Segoe UI", 12, "bold"), bg="#0078D7", fg="white", relief="flat", command=start_filtering)
btn_start.pack(fill="x", pady=20, ipady=8)

if __name__ == "__main__":
    root.mainloop()