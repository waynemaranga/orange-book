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
UPE_DIM: Path = THIS_DIR / "UPE-secpropsdimsprops-Eurocode3-UK-08_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    UPE_DATA: DataFrame = pd.read_excel(io=UPE_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    UPE_DF: DataFrame = pd.DataFrame(data=UPE_DATA)
    
    UPE_DF["histar_fy"] = UPE_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Process UPE section designations - all follow simple "UPE [size]" format
    # Function to process each designation
    def process_upe_designation(section_designation):
        # Remove 'UPE' prefix and strip leading/trailing spaces
        designation_part = section_designation.replace("UPE", "", 1).strip()
        
        # For UPE, it's just a size number like "400", "360", etc.
        size = designation_part
        designation = f"UPE-{size}"
        serial_size = f"UPE-{size}"  # Same as designation for UPE
        
        return designation, serial_size
    
    # Apply the processing function
    processed = UPE_DF["section_designation"].apply(process_upe_designation)
    UPE_DF["designation"] = processed.str[0]
    UPE_DF["serial_size"] = processed.str[1]

    _serial_size: Series = UPE_DF.pop("serial_size")  # Remove the 'serial_size' column
    UPE_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = UPE_DF.pop("designation")  # Remove the 'designation' column
    UPE_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    UPE_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    UPE_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{UPE_DIM} - exists: {UPE_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(UPE_DF)} UPE sections...")
    print(f"Columns: {', '.join(UPE_DF.columns.to_list()[:5])}...")
    process_json(dataframe=UPE_DF, json_file="UPE.json")
    print("UPE processing complete!")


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