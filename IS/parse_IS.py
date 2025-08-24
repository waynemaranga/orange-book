# Parse Indian Standard (IS) sections from the Excel
from pathlib import Path
from typing import OrderedDict
import pandas as pd
from pandas import DataFrame as DataFrame
import json

IS_FILE: Path = Path(__file__).parent / "IS.xlsx"

def process_section_data(dframe: DataFrame, section_name: str) -> DataFrame:
    """
    Helper function for processing section data.
    Add your custom parsing logic here.
    """
    # TODO: Add your custom parsing/transformation logic here
    # For example:
    # - Data cleaning
    # - Unit conversions  
    # - Field transformations
    # - Validation
    # Perform serial size and other analysis per IS section type i.e all beams have serial sizes
    # all angles have sizes and thicknesses etc.
    
    return dframe

def main() -> None:
    ISEA: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="EA") # Equal Angles
    ISUA: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="UA") # Unequal Angles
    ISJB: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISJB") # Indian Standard Junior Beams
    ISLB: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISLB") # Indian Standard Light Beams
    ISMB: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISMB") # Indian Standard Medium-weight Beams
    ISWB: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISWB") # Indian Standard Wide Flange Beams
    ISHB: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISHB") # Indian Standard Heavy-weight Beams
    ISJC: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISJC") # Indian Standard Junior Channels
    ISLC: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISLC") # Indian Standard Light Channels
    ISMC: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISMC") # Indian Standard Medium-weight Channels
    ISNT: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISNT") # Indian Standard ...
    ISHT: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISHT") # Indian Standard ...
    ISST: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISST") # Indian Standard ...
    ISLT: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISLT") # Indian Standard ...
    ISJT: DataFrame = pd.read_excel(io=IS_FILE, engine="openpyxl", sheet_name="ISJT") # Indian Standard ...

    for [dframe, name] in [
        [ISEA, "ISEA"],
        [ISUA, "ISUA"],
        [ISJB, "ISJB"],
        [ISLB, "ISLB"],
        [ISMB, "ISMB"],
        [ISWB, "ISWB"],
        [ISHB, "ISHB"],
        [ISJC, "ISJC"],
        [ISLC, "ISLC"],
        [ISMC, "ISMC"],
        [ISNT, "ISNT"],
        [ISHT, "ISHT"],
        [ISST, "ISST"],
        [ISLT, "ISLT"],
        [ISJT, "ISJT"],
    ]:  
        # Rename 'Designation' to 'designation' for consistency
        dframe = dframe.rename(columns={"Designation": "designation"})
        
        # Apply custom processing logic
        dframe = process_section_data(dframe, name)

        # Create dict of dicts where key is 'designation'
        od: OrderedDict = OrderedDict()
        for _, row in dframe.iterrows():
            designation = row["designation"]
            # Skip rows with empty/NaN designations
            if pd.isna(designation) or designation == "":
                continue
            # Clean NaN values from the row data
            row_dict = row.to_dict()
            cleaned_dict = {k: (None if pd.isna(v) else v) for k, v in row_dict.items()}
            od[str(designation)] = cleaned_dict
        
        # Write to JSON file
        json_path = Path(__file__).parent / "jsons" / f"{name}.json"
        json_path.parent.mkdir(exist_ok=True)
        with open(json_path, 'w') as f:
            json.dump(od, f, indent=4)
        
        print(f"✓ Processed {name}: {len(od)} sections")

        # Uncomment these lines if you want other formats:
        # dframe.to_parquet(Path(__file__).parent / "parquets" / f"{name}.parquet")
        # dframe.to_csv(Path(__file__).parent / "csvs" / f"{name}.csv")

if __name__ == "__main__":
    print(IS_FILE, IS_FILE.is_file()) # .is_file() implies .exists()
    main()

    
    print("🐬")