import pandas as pd
def load_raw_data():
    df=pd.read_csv("data/raw/allprojects.csv",header=0,low_memory=False)
    return df
def drop_useless_columns(df):
    df=df.drop(columns=["AFOLU Activities"],errors="ignore")
    return df
def rename_columns(df):
    column_mapping = {
        "ID"                                  : "project_id",
        "Name"                                : "project_name",
        "Proponent"                           : "proponent",
        "Project Type"                        : "project_type",
        "Methodology"                         : "methodology",
        "Status"                              : "status",
        "Country/Area"                        : "country",
        "Estimated Annual Emission Reductions": "annual_emission_reductions",
        "Region"                              : "region",
        "Project Registration Date"           : "registration_date",
        "Crediting Period Start Date"         : "crediting_start",
        "Crediting Period End Date"           : "crediting_end"
    }
    df=df.rename(columns=column_mapping , errors="ignore")
    return df

def fill_missing_values(df):
    df["region"]=df["region"].fillna("Unknown")
    return df
def parse_dates(df):
    df["crediting_start"]=pd.to_datetime(df["crediting_start"],errors="coerce")
    df["crediting_end"]=pd.to_datetime(df["crediting_end"],errors="coerce")
    return df
def create_vintage_year(df):
    df["vintage_year"]=pd.to_numeric(
        df["crediting_start"].dt.year,errors="coerce")
    return df

def clean_project_type(df):
    df["project_type"]=(
        df["project_type"]
        .str.split(";")
        .str[0]
        .str.strip()
        )
    return df 

def simplify_status(df):
    status_mapping = {
        "Registered"                                          : "Active",
        "Under validation"                                    : "Pending",
        "Under development"                                   : "Pending",
        "Registration requested"                              : "Pending",
        "Verification approval requested"                     : "Pending",
        "Registration and verification approval requested"    : "Pending",
        "Crediting Period Renewal Requested"                  : "Pending",
        "Withdrawn"                                           : "Inactive",
        "Rejected by Administrator"                           : "Inactive",
        "Inactive"                                            : "Inactive",
        "Registration request denied"                         : "Inactive",
        "On Hold - see notification letter"                   : "Inactive",
        "Registration and verification approval request denied": "Inactive",
        "Verification approval request denied"                : "Inactive",
        "Late to verify"                                      : "Inactive",
        "Units Transferred from Approved GHG Program"         : "Active"
    }
    df["status"]=df["status"].map(status_mapping).fillna("Other")
    return df

def clean_emission_reductions(df):
    df["annual_emission_reductions"]=pd.to_numeric(
        df["annual_emission_reductions"].str.replace(",","",regex=False),
        errors="coerce"
    )
    return df

def save_cleaned_data(df):
    df.to_csv("data/processed/cleaned_projects.csv",index=False)
    print("Saved --> data/processed/cleaned_projects.csv")

def run_cleaning_pipeline():
    print("Starting cleaning pipeline....")

    df=load_raw_data()
    print(f" Loaded :{df.shape[0]}rows, {df.shape[1]}columns")

    df = drop_useless_columns(df)
    print(f"  Dropped cols: {df.shape[1]} columns remaining")

    df = rename_columns(df)
    print(f"  Renamed     : columns now in snake_case")

    df = fill_missing_values(df)
    print(f"  Filled      : missing region values")

    df = parse_dates(df)
    print(f"  Parsed      : date columns to datetime")

    df = create_vintage_year(df)
    print(f"  Created     : vintage_year column")

    df = clean_project_type(df)
    print(f"  Cleaned     : project_type — first type only")

    df = simplify_status(df)
    print(f"  Simplified  : status → Active / Pending / Inactive")

    df = clean_emission_reductions(df)
    print(f"  Cleaned     : annual_emission_reductions — numeric")

    save_cleaned_data(df)

    print("\nCleaning Complete")
    print(f"Final Shape : {df.shape[0]}rows,{df.shape[1]}columns")
    print("\nColumn names after cleaning : ")
    for col in df.columns:
        print(f"{col}")
    return df

if __name__=="__main__":
    run_cleaning_pipeline()