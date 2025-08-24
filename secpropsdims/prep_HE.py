from pathlib import Path
import pandas as pd
from pandas import DataFrame, Series
from typing import Any
from collections import OrderedDict
import os
import json
from tqdm import tqdm

CWD: Path = Path.cwd().absolute()
THIS_DIR: Path = Path(__file__).parent.absolute()
HE_DIM: Path = THIS_DIR / "HE-secpropsdimsprops-Eurocode3-UK-07_11_2023_EN.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    HE_DATA: DataFrame = pd.read_excel(io=HE_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    HE_DF: DataFrame = pd.DataFrame(data=HE_DATA)
    
    HE_DF["histar_fy"] = HE_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Process HE section designations to handle different variants
    # Remove 'HE' prefix and strip leading/trailing spaces
    temp_designation = HE_DF["section_designation"].str.replace("HE", "", regex=False).str.strip()
    
    # Function to process each designation
    def process_he_designation(designation_part):
        parts = designation_part.split()
        
        if len(parts) == 1:
            # Single part like "900" - this shouldn't happen but handle it
            return f"HE-{parts[0]}", f"HE-{parts[0]}"
        elif len(parts) == 2:
            size = parts[0]
            second_part = parts[1]
            
            if 'x' in second_part:
                # Case like "900 x 466" -> "HE-900x466"
                designation = f"HE-{size}x{second_part.replace('x', '').strip()}"
            else:
                # Case like "900 M" or "900 AA" -> "HE-900-M" or "HE-900-AA"
                designation = f"HE-{size}-{second_part}"
            
            serial_size = f"HE-{size}"
            return designation, serial_size
        elif len(parts) == 3:
            # Case like "1000 x 393" -> "HE-1000x393"
            size = parts[0]
            dimension = parts[2]
            designation = f"HE-{size}x{dimension}"
            serial_size = f"HE-{size}"
            return designation, serial_size
        else:
            # Fallback for unexpected formats
            return f"HE-{'-'.join(parts)}", f"HE-{parts[0]}"
    
    # Apply the processing function
    processed = temp_designation.apply(process_he_designation)
    HE_DF["designation"] = processed.str[0]
    HE_DF["serial_size"] = processed.str[1]

    _serial_size: Series = HE_DF.pop("serial_size")  # Remove the 'serial_size' column
    HE_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = HE_DF.pop("designation")  # Remove the 'designation' column
    HE_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    HE_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    HE_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{HE_DIM} - exists: {HE_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(HE_DF)} HE sections...")
    print(f"Columns: {', '.join(HE_DF.columns.to_list()[:5])}...")
    process_json(dataframe=HE_DF, json_file="HE.json")
    print("HE processing complete!")


def process_json(dataframe: DataFrame, json_file: str) -> None:
    print(f"Writing {len(dataframe)} sections to {json_file}...")
    
    json_object = {}
    
    # Progress bar for processing rows
    for (idx, row) in tqdm(dataframe.iterrows(), 
                          total=len(dataframe), 
                          desc="Processing sections", 
                          unit="section"):
        designation_ = row["designation"]
        section_data = OrderedDict()
        
        # Add all columns except designation first
        for col in dataframe.columns:
            if col != "designation":
                section_data[col] = row[col]

        # Add designation and move to beginning
        section_data["designation"] = designation_
        section_data.move_to_end("designation", last=False)
        json_object[designation_] = section_data

    # Write JSON file
    json_path = JSON_DIR / json_file
    with open(file=json_path, mode="w") as file:
        json.dump(obj=json_object, fp=file, indent=2)
    
    print(f"Successfully wrote {len(json_object)} sections to: {json_path}")
    print(f"File size: {json_path.stat().st_size / 1024:.1f} KB")

if __name__ == "__main__":
    main()