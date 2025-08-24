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
HL_HLZ_DIM: Path = THIS_DIR / "HL-HLZ-secpropsdimsprops-Eurocode3-UK-07_11_2023_EN.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    HL_HLZ_DATA: DataFrame = pd.read_excel(io=HL_HLZ_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    HL_HLZ_DF: DataFrame = pd.DataFrame(data=HL_HLZ_DATA)
    
    HL_HLZ_DF["histar_fy"] = HL_HLZ_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Process HL/HLZ section designations to handle different variants
    # Function to process each designation
    def process_hl_hlz_designation(section_designation):
        # Identify if it's HL or HLZ
        if section_designation.startswith("HLZ"):
            prefix = "HLZ"
            designation_part = section_designation.replace("HLZ", "", 1).strip()
        elif section_designation.startswith("HL"):
            prefix = "HL"
            designation_part = section_designation.replace("HL", "", 1).strip()
        else:
            # Fallback for unexpected formats
            return section_designation, section_designation
        
        parts = designation_part.split()
        
        if len(parts) == 2:
            size = parts[0]
            second_part = parts[1]
            
            if 'x' in second_part:
                # Case like "1100 x 607" -> "HL-1100x607" or "HLZ-1100x607"
                mass = second_part.replace('x', '').strip()
                designation = f"{prefix}-{size}x{mass}"
            else:
                # Case like "1100 D" or "1000 AA" -> "HLZ-1100-D" or "HL-1000-AA"
                designation = f"{prefix}-{size}-{second_part}"
            
            serial_size = f"{prefix}-{size}"
            return designation, serial_size
        elif len(parts) == 3 and parts[1] == 'x':
            # Case like "1100 x 607" -> "HL-1100x607"
            size = parts[0]
            mass = parts[2]
            designation = f"{prefix}-{size}x{mass}"
            serial_size = f"{prefix}-{size}"
            return designation, serial_size
        else:
            # Fallback for unexpected formats
            return f"{prefix}-{'-'.join(parts)}", f"{prefix}-{parts[0] if parts else 'unknown'}"
    
    # Apply the processing function
    processed = HL_HLZ_DF["section_designation"].apply(process_hl_hlz_designation)
    HL_HLZ_DF["designation"] = processed.str[0]
    HL_HLZ_DF["serial_size"] = processed.str[1]

    _serial_size: Series = HL_HLZ_DF.pop("serial_size")  # Remove the 'serial_size' column
    HL_HLZ_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = HL_HLZ_DF.pop("designation")  # Remove the 'designation' column
    HL_HLZ_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    HL_HLZ_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    HL_HLZ_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{HL_HLZ_DIM} - exists: {HL_HLZ_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(HL_HLZ_DF)} HL/HLZ sections...")
    print(f"Columns: {', '.join(HL_HLZ_DF.columns.to_list()[:5])}...")
    process_json(dataframe=HL_HLZ_DF, json_file="HL_HLZ.json")
    print("HL/HLZ processing complete!")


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