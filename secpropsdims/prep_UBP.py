from pathlib import Path
import pandas as pd
from pandas import DataFrame, Series
from typing import Any
from collections import OrderedDict
import os
import json

CWD: Path = Path.cwd()

UBP_DIM: Path = Path.cwd() / ".excel/sections/UBP-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
UBP_DATA: DataFrame = pd.read_excel(io=UBP_DIM, engine='openpyxl', sheet_name="datasheet", header=0)
UBP_DF: DataFrame = pd.DataFrame(data=UBP_DATA)

UBP_DF["is_additional"] = UBP_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
UBP_DF["designation"] = UBP_DF.apply(lambda row: str(row.iloc[0]) + str(row.iloc[1]), axis=1) # 'serial_size' + 'mass_marker' 
UBP_DF["designation"] = UBP_DF["designation"].str.replace(" ", "") 
UBP_DF["serial_size"] = UBP_DF["serial_size"].str.replace(" ", "")
UBP_DF.drop(UBP_DF.columns[1], axis=1, inplace=True) # drop 'mass_marker' column
_designation: Series = UBP_DF.pop("designation")  # Remove the 'designation' column
UBP_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def UBP_json(dataframe, json_file) -> None:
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
    print(UBP_DIM.exists())
    print(UBP_DF.head())
    print(UBP_DF.columns)
    UBP_json(dataframe=UBP_DF, json_file="UBP.json")
    print("\n 😁", end="\n")