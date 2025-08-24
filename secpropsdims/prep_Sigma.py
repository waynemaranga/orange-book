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
Sigma_DIM: Path = THIS_DIR / "S-secpropsdimsprops-Eurocode3-UK-06_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    Sigma_DATA: DataFrame = pd.read_excel(io=Sigma_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    Sigma_DF: DataFrame = pd.DataFrame(data=Sigma_DATA)
    
    # Check if histar_fy column exists, if not create it
    if "histar_fy" in Sigma_DF.columns:
        Sigma_DF["histar_fy"] = Sigma_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True)
    else:
        Sigma_DF["histar_fy"] = False  # Default value for all sections
    
    # -- Process Sigma section designations - they follow pattern like "A140100", "D450400"
    # Keep designation as-is, but extract serial size from the pattern
    def process_sigma_designation(section_designation):
        # For Sigma sections, keep designation as-is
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
    processed = Sigma_DF["section_designation"].apply(process_sigma_designation)
    Sigma_DF["designation"] = processed.str[0]
    Sigma_DF["serial_size"] = processed.str[1]

    _serial_size: Series = Sigma_DF.pop("serial_size")  # Remove the 'serial_size' column
    Sigma_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = Sigma_DF.pop("designation")  # Remove the 'designation' column
    Sigma_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    Sigma_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    Sigma_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{Sigma_DIM} - exists: {Sigma_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(Sigma_DF)} Sigma sections...")
    print(f"Columns: {', '.join(Sigma_DF.columns.to_list()[:5])}...")
    process_json(dataframe=Sigma_DF, json_file="Sigma.json")
    print("Sigma processing complete!")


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