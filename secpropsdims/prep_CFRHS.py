from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json

CWD: Path = Path.cwd()

CFRHS_DIM: Path = Path.cwd() / ".excel/sections/CFRHS-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
CFRHS_DATA: DataFrame = pd.read_excel(io=CFRHS_DIM, engine="openpyxl", sheet_name="datasheet", header=0)
CFRHS_DF: DataFrame = pd.DataFrame(data=CFRHS_DATA)

CFRHS_DF["is_additional"] = CFRHS_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True)
CFRHS_DF["designation"] = CFRHS_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'hxb' + 'thickness'
CFRHS_DF["designation"] = CFRHS_DF["designation"].str.replace(" ", "") 
CFRHS_DF["hxb"] = CFRHS_DF["hxb"].str.replace(" ", "")
_designation = CFRHS_DF.pop("designation")  # Remove the 'designation' column
CFRHS_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def CFRHS_json(dataframe: DataFrame, json_file: str) -> None:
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
    print(CFRHS_DIM.exists())
    print(CFRHS_DF.head())
    print(CFRHS_DF.columns.to_list())
    CFRHS_json(dataframe=CFRHS_DF, json_file="CFRHS.json")

    print("\n 😁", end="\n")