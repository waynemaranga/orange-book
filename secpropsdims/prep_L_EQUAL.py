from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json
import os

CWD: Path = Path.cwd().absolute()
THIS_DIR: Path = Path(__file__).parent.absolute()
L_EQUAL_DIM: Path = THIS_DIR / "L-equal-secpropsdimsprops-Eurocode3-UK-07_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    L_EQUAL_DATA: DataFrame = pd.read_excel(io=L_EQUAL_DIM, engine="openpyxl", sheet_name="Sheet2", header=0)
    L_EQUAL_DF: DataFrame = pd.DataFrame(data=L_EQUAL_DATA)

    L_EQUAL_DF["histar_fy"] = L_EQUAL_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True)
    L_EQUAL_DF["designation"] = L_EQUAL_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'h x h' + 't'
    L_EQUAL_DF["designation"] = L_EQUAL_DF["designation"].str.replace(" ", "") 
    L_EQUAL_DF["hxh"] = L_EQUAL_DF["hxh"].str.replace(" ", "")
    _designation = L_EQUAL_DF.pop("designation")  # Remove the 'designation' column
    L_EQUAL_DF.insert(0, "designation", _designation)  # Insert 'designation' column at the beginning

    L_EQUAL_DF.rename(columns={"I_T": "I_t"}, inplace=True)  # Rename I_T to I_t
    L_EQUAL_DF.rename(columns={"r1": "r_1"}, inplace=True)  # Rename r1 to r_1
    L_EQUAL_DF.rename(columns={"r2": "r_2"}, inplace=True)  # Rename r2 to r_2
    

    print(L_EQUAL_DIM.exists())
    print(L_EQUAL_DF.head())
    print(L_EQUAL_DF.columns.to_list())
    L_EQUAL_json(dataframe=L_EQUAL_DF, json_file="L_EQUAL.json")
    print("\n 😁", end="\n")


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
    main()