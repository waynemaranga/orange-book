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
IPE_DIM: Path = THIS_DIR / "IPE-secpropsdimsprops-Eurocode3-UK-07_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    IPE_DATA: DataFrame = pd.read_excel(io=IPE_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    IPE_DF: DataFrame = pd.DataFrame(data=IPE_DATA)
    
    IPE_DF["histar_fy"] = IPE_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Process IPE section designations to handle different variants
    # Function to process each designation
    def process_ipe_designation(section_designation):
        # Remove 'IPE' prefix and strip leading/trailing spaces
        designation_part = section_designation.replace("IPE", "", 1).strip()
        parts = designation_part.split()
        
        if len(parts) == 1:
            # Case like "600" or "100" -> "IPE-600", "IPE-100"
            size = parts[0]
            designation = f"IPE-{size}"
            serial_size = f"IPE-{size}"
            return designation, serial_size
        elif len(parts) == 2:
            # Could be letter + size, size + letter, or size + x + mass
            first_part = parts[0]
            second_part = parts[1]
            
            if 'x' in second_part:
                # Case like "750 x 220" -> "IPE-750x220"
                size = first_part
                mass = second_part.replace('x', '').strip()
                designation = f"IPE-{size}x{mass}"
                serial_size = f"IPE-{size}"
                return designation, serial_size
            elif first_part.isalpha():
                # Case like "A 600" or "AA 240" -> "IPE-600-A", "IPE-240-AA"
                letter = first_part
                size = second_part
                designation = f"IPE-{size}-{letter}"
                serial_size = f"IPE-{size}"
                return designation, serial_size
            elif second_part.isalpha():
                # This shouldn't happen based on your examples, but handle it
                size = first_part
                letter = second_part
                designation = f"IPE-{size}-{letter}"
                serial_size = f"IPE-{size}"
                return designation, serial_size
            else:
                # Fallback
                designation = f"IPE-{'-'.join(parts)}"
                serial_size = f"IPE-{first_part}"
                return designation, serial_size
        elif len(parts) == 3:
            # Case like "750 x 220" -> "IPE-750x220"
            if parts[1] == 'x':
                size = parts[0]
                mass = parts[2]
                designation = f"IPE-{size}x{mass}"
                serial_size = f"IPE-{size}"
                return designation, serial_size
            else:
                # Fallback for unexpected 3-part formats
                designation = f"IPE-{'-'.join(parts)}"
                serial_size = f"IPE-{parts[0]}"
                return designation, serial_size
        else:
            # Fallback for unexpected formats
            designation = f"IPE-{'-'.join(parts)}"
            serial_size = f"IPE-{parts[0] if parts else 'unknown'}"
            return designation, serial_size
    
    # Apply the processing function
    processed = IPE_DF["section_designation"].apply(process_ipe_designation)
    IPE_DF["designation"] = processed.str[0]
    IPE_DF["serial_size"] = processed.str[1]

    _serial_size: Series = IPE_DF.pop("serial_size")  # Remove the 'serial_size' column
    IPE_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = IPE_DF.pop("designation")  # Remove the 'designation' column
    IPE_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    IPE_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    IPE_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{IPE_DIM} - exists: {IPE_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(IPE_DF)} IPE sections...")
    print(f"Columns: {', '.join(IPE_DF.columns.to_list()[:5])}...")
    process_json(dataframe=IPE_DF, json_file="IPE.json")
    print("IPE processing complete!")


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