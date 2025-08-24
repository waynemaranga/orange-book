from pathlib import Path
import pandas as pd
from pandas import DataFrame, Series
from typing import Any
from collections import OrderedDict
import os
import json

CWD: Path = Path.cwd()

UB_DIM: Path = Path.cwd() / ".excel/sections/UB-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
UB_DATA: DataFrame = pd.read_excel(io=UB_DIM, engine='openpyxl', sheet_name="datasheet", header=0)
UB_DF: DataFrame = pd.DataFrame(data=UB_DATA)

UB_DF["is_additional"] = UB_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
UB_DF["designation"] = UB_DF.apply(lambda row: str(row.iloc[0]) + str(row.iloc[1]), axis=1) # 'serial_size' + 'mass_marker' 
UB_DF["designation"] = UB_DF["designation"].str.replace(" ", "") 
UB_DF["serial_size"] = UB_DF["serial_size"].str.replace(" ", "")
UB_DF.drop(UB_DF.columns[1], axis=1, inplace=True) # drop 'mass_marker' column
_designation: Series = UB_DF.pop("designation")  # Remove the 'designation' column
UB_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def ub_json(dataframe, json_file) -> None:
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

    with open(file=f"{CWD}/json/sections/{json_file}", mode="w") as file:
        json.dump(obj=json_object, fp=file, indent=2)

if __name__ == "__main__":
    print(UB_DIM.exists())
    print(UB_DF.head())
    print(UB_DF.columns)
    ub_json(dataframe=UB_DF, json_file="UB.json")
    print("\n 😁", end="\n")