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
UPN_DIM: Path = THIS_DIR / "UPN-secpropsdimsprops-Eurocode3-UK-09_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    UPN_DATA: DataFrame = pd.read_excel(io=UPN_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    UPN_DF: DataFrame = pd.DataFrame(data=UPN_DATA)
    
    UPN_DF["histar_fy"] = UPN_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Process UPN section designations - all follow simple "UPN [size]" format
    # Function to process each designation
    def process_upe_designation(section_designation):
        # Remove 'UPN' prefix and strip leading/trailing spaces
        designation_part = section_designation.replace("UPN", "", 1).strip()
        
        # For UPN, it's just a size number like "400", "360", etc.
        size = designation_part
        designation = f"UPN-{size}"
        serial_size = f"UPN-{size}"  # Same as designation for UPN
        
        return designation, serial_size
    
    # Apply the processing function
    processed = UPN_DF["section_designation"].apply(process_upe_designation)
    UPN_DF["designation"] = processed.str[0]
    UPN_DF["serial_size"] = processed.str[1]

    _serial_size: Series = UPN_DF.pop("serial_size")  # Remove the 'serial_size' column
    UPN_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = UPN_DF.pop("designation")  # Remove the 'designation' column
    UPN_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    UPN_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    UPN_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)
    
    UPN_DF.rename(columns={"r1": "r_1"}, inplace=True)  # Rename r1 to r_1
    UPN_DF.rename(columns={"r2": "r_2"}, inplace=True)  # Rename r2 to r_2


    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{UPN_DIM} - exists: {UPN_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(UPN_DF)} UPN sections...")
    print(f"Columns: {', '.join(UPN_DF.columns.to_list()[:5])}...")
    process_json(dataframe=UPN_DF, json_file="UPN.json")
    print("UPN processing complete!")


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