from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json
import os

CWD: Path = Path.cwd().absolute()
THIS_DIR: Path = Path(__file__).parent.absolute()
L_UNEQUAL_DIM: Path = THIS_DIR / "L-unequal-secpropsdimsprops-Eurocode3-UK-08_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    L_UNEQUAL_DATA: DataFrame = pd.read_excel(io=L_UNEQUAL_DIM, engine="openpyxl", sheet_name="Sheet2", header=0)
    L_UNEQUAL_DF: DataFrame = pd.DataFrame(data=L_UNEQUAL_DATA)

    L_UNEQUAL_DF["histar_fy"] = L_UNEQUAL_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True)
    L_UNEQUAL_DF["designation"] = L_UNEQUAL_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'h x h' + 't'
    L_UNEQUAL_DF["designation"] = L_UNEQUAL_DF["designation"].str.replace(" ", "") 
    L_UNEQUAL_DF["hxb"] = L_UNEQUAL_DF["hxb"].str.replace(" ", "")
    _designation = L_UNEQUAL_DF.pop("designation")  # Remove the 'designation' column
    L_UNEQUAL_DF.insert(0, "designation", _designation)  # Insert 'designation' column at the beginning

    L_UNEQUAL_DF.rename(columns={"I_T": "I_t"}, inplace=True)  # Rename I_T to I_t
    L_UNEQUAL_DF.rename(columns={"r1": "r_1"}, inplace=True)  # Rename r1 to r_1
    L_UNEQUAL_DF.rename(columns={"r2": "r_2"}, inplace=True)  # Rename r2 to r_2
    L_UNEQUAL_DF.rename(columns={"cy": "c_y"}, inplace=True)  # Rename r2 to r_2
    L_UNEQUAL_DF.rename(columns={"cz": "c_z"}, inplace=True)  # Rename r2 to r_2
    # FUTURE: TODO: drop the histar_fy (as well as is_additional) from EU/UK JSONs with one script
    # TODO: the same script should collect all columns for documentation
    

    print(L_UNEQUAL_DIM.exists())
    print(L_UNEQUAL_DF.head())
    print(L_UNEQUAL_DF.columns.to_list())
    L_UNEQUAL_json(dataframe=L_UNEQUAL_DF, json_file="L_UNEQUAL.json")
    print("\n 😁", end="\n")


def L_UNEQUAL_json(dataframe: DataFrame, json_file: str) -> None:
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