from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json

CWD: Path = Path.cwd()

PFC_DIM: Path = Path.cwd() / ".excel/sections/PFC-secpropsdimsprops-EC3UKNA-UK-11-07-2024.xlsx"
PFC_DATA: DataFrame = pd.read_excel(io=PFC_DIM, engine="openpyxl", sheet_name="datasheet", header=0)
PFC_DF: DataFrame = pd.DataFrame(data=PFC_DATA)

PFC_DF["is_additional"] = PFC_DF["is_additional"].apply(lambda x: False if pd.isnull(x) else True)
PFC_DF["designation"] = PFC_DF.apply(lambda row: str(row.iloc[0]) + str(row.iloc[1]), axis=1) # 'serial_size' + 'mass_marker' 
PFC_DF["designation"] = PFC_DF["designation"].str.replace(" ", "") 
PFC_DF["serial_size"] = PFC_DF["serial_size"].str.replace(" ", "")
PFC_DF.drop(PFC_DF.columns[1], axis=1, inplace=True) # drop 'mass_marker' column
_designation = PFC_DF.pop("designation")  # Remove the 'designation' column
PFC_DF.insert(loc=0, column="designation", value=_designation)  # Insert 'designation' column at the beginning

def PFC_json(dataframe, json_file):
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
    print(PFC_DIM.exists())
    print(PFC_DF.head())
    print(PFC_DF.columns)
    PFC_json(dataframe=PFC_DF, json_file="PFC.json")

    print("\n 😁", end="\n")