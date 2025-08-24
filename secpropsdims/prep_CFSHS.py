from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json

CWD: Path = Path.cwd()

CFSHS_DIM: Path = Path.cwd() / ".excel/sections/CFSHS-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
CFSHS_DATA: DataFrame = pd.read_excel(io=CFSHS_DIM, engine="openpyxl", sheet_name="datasheet", header=0)
CFSHS_DF: DataFrame = pd.DataFrame(data=CFSHS_DATA)

CFSHS_DF["is_additional"] = CFSHS_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True)
CFSHS_DF["designation"] = CFSHS_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'h x h' + 't' 
CFSHS_DF["designation"] = CFSHS_DF["designation"].str.replace(" ", "") 
CFSHS_DF["hxh"] = CFSHS_DF["hxh"].str.replace(" ", "")
_designation = CFSHS_DF.pop("designation")  # Remove the 'designation' column
CFSHS_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def CFSHS_json(dataframe: DataFrame, json_file: str) -> None:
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
    # print(CFSHS_DIM.exists())
    print(CFSHS_DF.head())
    print(CFSHS_DF.columns.to_list())
    CFSHS_json(dataframe=CFSHS_DF, json_file="CFSHS.json")

    print("\n 😁", end="\n")