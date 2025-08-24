# Parse Indian Standard (IS) sections from the Excel
from pathlib import Path
import polars as pl
from polars import DataFrame

IS_FILE: Path = Path(__file__).parent / "IS.xlsx"

def main() -> None:
    ISEA: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="EA") # Equal Angles
    ISUA: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="UA") # Unequal Angles
    ISJB: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISJB") # Indian Standard Junior Beams
    ISLB: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISLB") # Indian Standard Light Beams
    ISMB: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISMB") # Indian Standard Medium-weight Beams
    ISWB: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISWB") # Indian Standard Wide Flange Beams
    ISHB: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISHB") # Indian Standard Heavy-weight Beams
    ISJC: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISJC") # Indian Standard Junior Channels
    ISLC: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISLC") # Indian Standard Light Channels
    ISMC: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISMC") # Indian Standard Medium-weight Channels
    ISNT: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISNT") # Indian Standard ...
    ISHT: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISHT") # Indian Standard ...
    ISST: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISST") # Indian Standard ...
    ISLT: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISLT") # Indian Standard ...
    ISJT: DataFrame = pl.read_excel(source=IS_FILE, sheet_name="ISJT") # Indian Standard ...

    for [df, name] in [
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
        # df.write_parquet(Path(__file__).parent / "parquets" / f"{name}.parquet")
        # df.write_json(Path(__file__).parent / "jsons" / f"{name}.json")
        df.write_csv(Path(__file__).parent / "csvs" / f"{name}.csv")

if __name__ == "__main__":
    print(IS_FILE, IS_FILE.is_file()) # .is_file() implies .exists()
    main()

    
    print("🐬")