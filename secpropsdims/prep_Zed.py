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
Zed_DIM: Path = THIS_DIR / "Z-secpropsdimsprops-Eurocode3-UK-06_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    Zed_DATA: DataFrame = pd.read_excel(io=Zed_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    Zed_DF: DataFrame = pd.DataFrame(data=Zed_DATA)
    
    # Check if histar_fy column exists, if not create it
    if "histar_fy" in Zed_DF.columns:
        Zed_DF["histar_fy"] = Zed_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True)
    else:
        Zed_DF["histar_fy"] = False  # Default value for all sections
    
    # -- Process Zed section designations - they follow pattern like "A140100", "D450400"
    # Keep designation as-is, but extract serial size from the pattern
    def process_sigma_designation(section_designation):
        # For Zed sections, keep designation as-is
        designation = section_designation
        
        # Extract serial size: letter + first number group
        # Pattern: A140100 -> A140, D450400 -> D450
        import re
        match = re.match(r'^([A-Z])(\d{3})', section_designation)
        if match:
            letter = match.group(1)
            first_numbers = match.group(2)
            serial_size = f"{letter}{first_numbers}"
        else:
            # Fallback if pattern doesn't match expected format
            serial_size = section_designation
        
        return designation, serial_size
    
    # Apply the processing function
    processed = Zed_DF["section_designation"].apply(process_sigma_designation)
    Zed_DF["designation"] = processed.str[0]
    Zed_DF["serial_size"] = processed.str[1]

    _serial_size: Series = Zed_DF.pop("serial_size")  # Remove the 'serial_size' column
    Zed_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = Zed_DF.pop("designation")  # Remove the 'designation' column
    Zed_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    Zed_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    Zed_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{Zed_DIM} - exists: {Zed_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(Zed_DF)} Zed sections...")
    print(f"Columns: {', '.join(Zed_DF.columns.to_list()[:5])}...")
    process_json(dataframe=Zed_DF, json_file="Zed.json")
    print("Zed processing complete!")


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