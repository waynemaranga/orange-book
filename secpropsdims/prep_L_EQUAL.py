from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json

CWD: Path = Path.cwd()

L_EQUAL_DIM: Path = Path.cwd() / ".excel/sections/L-equal-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
L_EQUAL_DATA: DataFrame = pd.read_excel(io=L_EQUAL_DIM, engine="openpyxl", sheet_name="datasheet", header=0)
L_EQUAL_DF: DataFrame = pd.DataFrame(data=L_EQUAL_DATA)

L_EQUAL_DF["is_additional"] = L_EQUAL_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True)
L_EQUAL_DF["designation"] = L_EQUAL_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'h x h' + 't'
L_EQUAL_DF["designation"] = L_EQUAL_DF["designation"].str.replace(" ", "") 
L_EQUAL_DF["hxh"] = L_EQUAL_DF["hxh"].str.replace(" ", "")
_designation = L_EQUAL_DF.pop("designation")  # Remove the 'designation' column
L_EQUAL_DF.insert(0, "designation", _designation)  # Insert 'designation' column at the beginning

def L_EQUAL_json(dataframe: DataFrame, json_file: str) -> None:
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
    print(L_EQUAL_DIM.exists())
    print(L_EQUAL_DF.head())
    print(L_EQUAL_DF.columns)
    L_EQUAL_json(dataframe=L_EQUAL_DF, json_file="L_EQUAL.json")
    print("\n 😁", end="\n")