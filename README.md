# Universal CSV/TSV Chunk Filter
A lightweight Python tool to filter massive datasets without crashing your RAM.

##  Why this tool?
Working with large datasets (like i personaly did with OpenFoodFacts) can be difficult because they often don't fit into the memory (RAM). This tool uses **Pandas Chunking** to process files line by line and saves only the data you actually need.

## Features
- **Memory Efficient:** Processes files in chunks of 100,000 rows.(easily changabel to a higher amount under chunk size var)
- **Universal:** Works with any CSV or TSV file.
- **Auto-Compression:** Saves output as `.gz` to save disk space.
- **Easy to use:** by running the python skript you get an easy understanding of what to do 


## How it works
The script reads the input file in small pieces (chunks). For each piece, it searches for a specific keyword in a column of your choice. Only the matching rows are written to the new file.
whilest the new file is just an overwrite of your existing one which will save you storage 

## What to watch out for
TSV is more or less just experimental
broken lines arent fixed yet 



##  Installation & Usage
1. Clone this repository:
   git clone [https://github.com/philipp1337-coder/universal-csv-filter.git]

if you dont allready have them bash instal pip install pandas 

In Order to use it just run:python csv_converter.py
