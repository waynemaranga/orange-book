from pathlib import Path
import pandas as pd
from pandas import DataFrame
from collections import OrderedDict
import json
import os

CWD: Path = Path.cwd().absolute()
THIS_DIR: Path = Path(__file__).parent.absolute()
L_UNEQUAL_B2B_DIM: Path = THIS_DIR / "L-unequal-B2B-secpropsdimsprops-Eurocode3-UK-08_11_2023.xlsx"
JSON_DIR: Path = Path(__file__).parent.parent.absolute() / "json" / "sections"
os.makedirs(name=JSON_DIR, exist_ok=True)  # Ensure the JSON directory exists

def main() -> None:
    L_UNEQUAL_B2B_DATA: DataFrame = pd.read_excel(io=L_UNEQUAL_B2B_DIM, engine="openpyxl", sheet_name="Sheet2", header=0)
    L_UNEQUAL_B2B_DF: DataFrame = pd.DataFrame(data=L_UNEQUAL_B2B_DATA)

    L_UNEQUAL_B2B_DF["histar_fy"] = L_UNEQUAL_B2B_DF["histar_fy"].apply(lambda x: False if pd.isnull(x) else True)
    L_UNEQUAL_B2B_DF["designation"] = L_UNEQUAL_B2B_DF.apply(lambda row: str(row.iloc[0]) + "x" + str(row.iloc[1]), axis=1) # 'h x h' + 't'
    L_UNEQUAL_B2B_DF["designation"] = L_UNEQUAL_B2B_DF["designation"].str.replace(" ", "") 
    L_UNEQUAL_B2B_DF["hxb"] = L_UNEQUAL_B2B_DF["hxb"].str.replace(" ", "")
    _designation = L_UNEQUAL_B2B_DF.pop("designation")  # Remove the 'designation' column
    L_UNEQUAL_B2B_DF.insert(0, "designation", _designation)  # Insert 'designation' column at the beginning

    L_UNEQUAL_B2B_DF.rename(columns={"I_T": "I_t"}, inplace=True)  # Rename I_T to I_t
    L_UNEQUAL_B2B_DF.rename(columns={"mass_per_metre": "total_mass_per_metre"}, inplace=True)  # ...
    L_UNEQUAL_B2B_DF.rename(columns={"A": "total_area"}, inplace=True)  # ...
    L_UNEQUAL_B2B_DF.rename(columns={"ny": "n_y"}, inplace=True)  # Rename r2 to r_2

   

    print(L_UNEQUAL_B2B_DIM.exists())
    print(L_UNEQUAL_B2B_DF.head())
    print(L_UNEQUAL_B2B_DF.columns.to_list())
    L_UNEQUAL_B2B_json(dataframe=L_UNEQUAL_B2B_DF, json_file="L_UNEQUAL_B2B.json")
    print("\n 😁", end="\n")


def L_UNEQUAL_B2B_json(dataframe: DataFrame, json_file: str) -> None:
    json_object = {}
    for (idx,row) in (dataframe.iterrows()):  # fmt: skip
        # idx shows not accessed by Pylance, but necessary to unpack dataframe.iterrows() return value which is a tuple # see docs
        designation_ = row["designation"]
        section_data = OrderedDict()  # using ordered dictionary to move Designation key to first item # fmt: skip
        i_zz = OrderedDict()
        
        for col in dataframe.columns.to_list()[:10]: # ['designation', 'hxb', 't', 'is_additional', 'total_mass_per_metre', 'n_y', 'total_area', 'I_yy', 'i_yy', 'W_el_yy']
            if col != "designation":
                section_data[col] = row[col]
        for col in dataframe.columns.to_list()[10:]: # [0, 8, 10, 12, 15]
            i_zz[str(col)] = row[col]

        section_data["i_zz"] = i_zz      
        section_data["designation"] = designation_
        section_data.move_to_end("designation", last=False)  # last=False moves Designation row to beginning # fmt: skip
        json_object[designation_] = section_data

        with open(file=f"{CWD}/json/sections/{json_file}", mode="w") as file:
            json.dump(obj=json_object, fp=file, indent=2)

if __name__ == "__main__":
    main()