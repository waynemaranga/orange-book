from pathlib import Path
import pandas as pd
from pandas import DataFrame, Series
from typing import Any
from collections import OrderedDict
import os
import json

CWD: Path = Path.cwd().absolute()
THIS_DIR: Path = Path(__file__).parent.absolute()
UB_DIM: Path = THIS_DIR / "UB-secpropsdimsprops-Eurocode3-UK-07_11_2023_EN.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    UB_DATA: DataFrame = pd.read_excel(io=UB_DIM, engine='openpyxl', sheet_name="Sheet2", header=0)
    UB_DF: DataFrame = pd.DataFrame(data=UB_DATA)
    
    UB_DF["histar_fy"] = UB_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
    
    # -- Make 'designation' by taking 'section_designation', removing spaces and removing 'UB'
    UB_DF["designation"] = UB_DF["section_designation"].str.replace("UB", "", regex=False)
    UB_DF["designation"] = UB_DF["designation"].str.replace(" ", "") 

    # -- Make 'serial_size' by taking 'designation' by removing the mass marker i.e remove "x607" from "1100x400x607"
    # # rsplit("x", n=1) splits from right at the LAST "x" only, creating ["1100x400", "607"], then [0] takes the first part
    UB_DF["serial_size"] = UB_DF["designation"].str.rsplit("x", n=1).str[0]


    _serial_size: Series = UB_DF.pop("serial_size")  # Remove the 'serial_size' column
    UB_DF.insert(loc=1, column="serial_size", value=_serial_size)
    _designation: Series = UB_DF.pop("designation")  # Remove the 'designation' column
    UB_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning
    UB_DF.drop(columns=["section_designation"], inplace=True)  # Drop the original 'section_designation' column

    print(f"{CWD} - exists: {CWD.is_dir()}") # .is_dir() implies .exists()
    print(f"{THIS_DIR} - exists: {THIS_DIR.is_dir()}") # .is_dir() implies .exists()
    print(f"{UB_DIM} - exists: {UB_DIM.is_file()}") # .is_file() implies .exists()

    print(UB_DIM)
    print(UB_DIM.exists())
    print(UB_DF.head())
    print(UB_DF.columns.to_list())
    UB_json(dataframe=UB_DF, json_file="UB.json")
    # print("\n 😁", end="\n")


def UB_json(dataframe, json_file) -> None:
        json_object = {}
        for (idx,row) in (dataframe.iterrows()):  # fmt: skip
            # idx shows not accessed by Pylance, but necessary to unpack dataframe.iterrows() return value which is a tuple # see docs
            designation_ = row["designation"]
            section_data = OrderedDict()  # using ordered dictionary to move Designation key to first item # fmt: skip
            for col in dataframe.columns:
                if col != "designation":
                    section_data[col] = row[col]
    
            section_data["designation"] = designation_
            section_data.move_to_end("designation", last=False)  # last=False moves Designation row to beginning # fmt: skip
            json_object[designation_] = section_data
    
        with open(file=f"{JSON_DIR}/{json_file}", mode="w") as file:
            json.dump(obj=json_object, fp=file, indent=2)

if __name__ == "__main__":
    main()