from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json

CWD: Path = Path.cwd()

CFCHS_DIM: Path = Path.cwd() / ".excel/sections/CFCHS-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
CFCHS_DATA: DataFrame = pd.read_excel(io=CFCHS_DIM, engine="openpyxl", sheet_name="datasheet", header=0)
CFCHS_DF: DataFrame = pd.DataFrame(data=CFCHS_DATA)

CFCHS_DF["is_additional"] = CFCHS_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True)
CFCHS_DF["designation"] = CFCHS_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'outside_diameter' + 'thickness'
CFCHS_DF["designation"] = CFCHS_DF["designation"].str.replace(" ", "") 
# CFCHS_DF["d"] = CFCHS_DF["d"].str.replace(" ", "")
_designation = CFCHS_DF.pop("designation")  # Remove the 'designation' column
CFCHS_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def CFCHS_json(dataframe: DataFrame, json_file: str) -> None:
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
    print(CFCHS_DIM.exists())
    print(CFCHS_DF.head())
    print(CFCHS_DF.columns.to_list())
    CFCHS_json(dataframe=CFCHS_DF, json_file="CFCHS.json")

    print("\n 😁", end="\n")