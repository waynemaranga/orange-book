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
UC_DIM: Path = THIS_DIR / "UC-secpropsdimsprops-Eurocode3-UK-07_11_2023_EN.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    UC_DATA: DataFrame = pd.read_excel(io=UC_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    UC_DF: DataFrame = pd.DataFrame(data=UC_DATA)
    
    UC_DF["histar_fy"] = UC_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Make 'designation' by taking 'section_designation', removing spaces and removing 'UC'
    UC_DF["designation"] = UC_DF["section_designation"].str.replace("UC", "", regex=False)
    UC_DF["designation"] = UC_DF["designation"].str.replace(" ", "") 

    # -- Make 'serial_size' by taking 'designation' by removing the mass marker i.e remove "x607" from "1100x400x607"
    # # rsplit("x", n=1) splits from right at the LAST "x" only, creating ["1100x400", "607"], then [0] takes the first part
    UC_DF["serial_size"] = UC_DF["designation"].str.rsplit("x", n=1).str[0]

    _serial_size: Series = UC_DF.pop("serial_size")  # Remove the 'serial_size' column
    UC_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = UC_DF.pop("designation")  # Remove the 'designation' column
    UC_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    UC_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    # Rename columns I should have done in Excel; `I_T` to `I_t`, `sa_per_metre` to `surface_area_per_metre` and `sa_per_tonne` to `surface_area_per_tonne`
    UC_DF.rename(columns={"I_T": "I_t",
                          "sa_per_metre": "surface_area_per_metre",
                          "sa_per_tonne": "surface_area_per_tonne"}, inplace=True)

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{UC_DIM} - exists: {UC_DIM.is_file()}") # .is_file() implies .exists()

    print(f"Processing {len(UC_DF)} UC sections...")
    print(f"Columns: {', '.join(UC_DF.columns.to_list()[:5])}...")
    process_json(dataframe=UC_DF, json_file="UC.json")
    print("UC processing complete!")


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