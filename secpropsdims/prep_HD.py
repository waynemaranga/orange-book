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
HD_DIM: Path = THIS_DIR / "HD-secpropsdimsprops-Eurocode3-UK-07_11_2023_EN.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    HD_DATA: DataFrame = pd.read_excel(io=HD_DIM, engine='openpyxl', sheet_name="Sheet3", header=0)
    HD_DF: DataFrame = pd.DataFrame(data=HD_DATA)
    
    HD_DF["histar_fy"] = HD_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Process HD section designations - all follow "HD [size] x [mass]" format
    # Remove 'HD' prefix and strip leading/trailing spaces
    temp_designation = HD_DF["section_designation"].str.replace("HD", "", regex=False).str.strip()
    
    # Function to process each designation
    def process_hp_designation(designation_part):
        parts = designation_part.split()
        
        if len(parts) == 3 and parts[1] == 'x':
            # Case like "400 x 231" -> "HD-400x231"
            size = parts[0]
            mass = parts[2]
            designation = f"HD-{size}x{mass}"
            serial_size = f"HD-{size}"
            return designation, serial_size
        else:
            # Fallback for unexpected formats
            return f"HD-{'-'.join(parts)}", f"HD-{parts[0] if parts else 'unknown'}"
    
    # Apply the processing function
    processed = temp_designation.apply(process_hp_designation)
    HD_DF["designation"] = processed.str[0]
    HD_DF["serial_size"] = processed.str[1]

    _serial_size: Series = HD_DF.pop("serial_size")  # Remove the 'serial_size' column
    HD_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = HD_DF.pop("designation")  # Remove the 'designation' column
    HD_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    HD_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    HD_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{HD_DIM} - exists: {HD_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(HD_DF)} HD sections...")
    print(f"Columns: {', '.join(HD_DF.columns.to_list()[:5])}...")
    process_json(dataframe=HD_DF, json_file="HD.json")
    print("HD processing complete!")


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