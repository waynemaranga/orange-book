from pathlib import Path
import pandas as pd
from pandas import DataFrame, Series
from typing import Any
from collections import OrderedDict
import os
import json

CWD: Path = Path.cwd()

UC_DIM: Path = Path.cwd() / ".excel/sections/UC-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
UC_DATA: DataFrame = pd.read_excel(io=UC_DIM, engine='openpyxl', sheet_name="datasheet", header=0)
UC_DF: DataFrame = pd.DataFrame(data=UC_DATA)

UC_DF["is_additional"] = UC_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True) # additional sections
UC_DF["designation"] = UC_DF.apply(lambda row: str(row.iloc[0]) + str(row.iloc[1]), axis=1) # 'serial_size' + 'mass_marker' 
UC_DF["designation"] = UC_DF["designation"].str.replace(" ", "") 
UC_DF["serial_size"] = UC_DF["serial_size"].str.replace(" ", "")
UC_DF.drop(UC_DF.columns[1], axis=1, inplace=True) # drop 'mass_marker' column
_designation: Series = UC_DF.pop("designation")  # Remove the 'designation' column
UC_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def UC_json(dataframe, json_file) -> None:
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
    print(UC_DIM.exists())
    print(UC_DF.head())
    print(UC_DF.columns)
    UC_json(dataframe=UC_DF, json_file="UC.json")
    print("\n 😁", end="\n")