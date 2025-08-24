from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json

CWD: Path = Path.cwd()

HFCHS_DIM: Path = Path.cwd() / ".excel/sections/HFCHS-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
HFCHS_DATA: DataFrame = pd.read_excel(io=HFCHS_DIM, engine="openpyxl", sheet_name="datasheet", header=0)
HFCHS_DF: DataFrame = pd.DataFrame(data=HFCHS_DATA)

HFCHS_DF["is_additional"] = HFCHS_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True)
HFCHS_DF["designation"] = HFCHS_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'outside_diameter' + 'thickness'
HFCHS_DF["designation"] = HFCHS_DF["designation"].str.replace(" ", "") 
# HFCHS_DF["d"] = HFCHS_DF["d"].str.replace(" ", "")
_designation = HFCHS_DF.pop("designation")  # Remove the 'designation' column
HFCHS_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def HFCHS_json(dataframe: DataFrame, json_file: str) -> None:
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
    print(HFCHS_DIM.exists())
    print(HFCHS_DF.head())
    print(HFCHS_DF.columns)
    HFCHS_json(dataframe=HFCHS_DF, json_file="HFCHS.json")

    print("\n 😁", end="\n")