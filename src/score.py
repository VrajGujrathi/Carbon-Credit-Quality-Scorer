import pandas as pd
import numpy as np 

def load_cleaned_data():
    df=pd.read_csv("data/processed/cleaned_projects.csv",parse_dates=["crediting_start", "crediting_end", "registration_date"])
    return df
def load_methodology_tiers():
    tiers = pd.read_csv("data/reference/methodology_tiers.csv")
    return tiers
def merge_with_tiers(df, tiers):
    df = df.merge(
        tiers,
        left_on="methodology",
        right_on="methodology_code",
        how="left"
    )
    df["risk_score"]  = df["risk_score"].fillna(50)
    df["risk_tier"]   = df["risk_tier"].fillna("unknown")
    df["category"]    = df["category"].fillna("Unknown")

    return df
def compute_vintage_score(df):
    current_year = pd.Timestamp.now().year
    conditions = [
        df["vintage_year"] >= current_year - 3, 
        df["vintage_year"] >= current_year - 7,   
        df["vintage_year"] >= current_year - 12,  
        df["vintage_year"] >= current_year - 20,  
    ]
    values = [95, 75, 55, 35]
    df["vintage_score"] = np.select(conditions, values, default=15)
    df["vintage_score"] = df["vintage_score"].where(
        df["vintage_year"].notna(), other=40
    )
    return df
def compute_status_score(df):
    df["status_score"] = np.where(
        df["status"] == "Active", 100,
        np.where(
            df["status"] == "Pending", 50, 10
        )
    )
    return df
def compute_project_type_score(df):
    conditions = [
        df["project_type"].str.contains("Forestry|AFOLU|Reforestation|Afforestation",
            case=False, na=False),
        df["project_type"].str.contains("Agriculture", case=False, na=False),
        df["project_type"].str.contains("Waste", case=False, na=False),
        df["project_type"].str.contains("Energy", case=False, na=False),
        df["project_type"].str.contains("Transport", case=False, na=False),
    ]
    values = [78, 62, 60, 65, 45]
    df["type_score"] = np.select(conditions, values, default=50)
    return df
def compute_composite_score(df):
    weights = [0.30, 0.25, 0.25, 0.20]

    score_matrix = np.column_stack([
        df["risk_score"],
        df["vintage_score"],
        df["status_score"],
        df["type_score"]
    ])
    df["composite_score"] = np.average(score_matrix, weights=weights, axis=1)
    df["composite_score"] = np.average(score_matrix, weights=weights, axis=1)
    return df
def assign_grade(df):
    conditions = [
        df["composite_score"] >= 70,
        df["composite_score"] >= 45,
    ]
    values = ["Gold", "Silver"]
    df["grade"] = np.select(conditions, values, default="Bronze")
    return df
def rank_within_type(df):
    df["rank_in_type"] = (
        df.groupby("project_type")["composite_score"]
        .rank(ascending=False, method="min")
        .astype(int)
    )
    return df
def select_output_columns(df):
    output_cols = [
        "project_id",
        "project_name",
        "project_type",
        "methodology",
        "category",
        "status",
        "country",
        "vintage_year",
        "risk_tier",
        "risk_score",
        "vintage_score",
        "status_score",
        "type_score",
        "composite_score",
        "grade",
        "rank_in_type"
    ]
    existing_cols = [col for col in output_cols if col in df.columns]
    return df[existing_cols]
def run_scoring_pipeline(df=None):
     print("Starting scoring pipeline...")
     if df is None:
         df = load_cleaned_data()
     print(f"  Loaded      : {df.shape[0]} projects")

     tiers = load_methodology_tiers()
     print(f"  Tiers loaded: {tiers.shape[0]} methodology entries")

     df = merge_with_tiers(df, tiers)
     print(f"  Merged      : methodology tiers joined")

     df = compute_vintage_score(df)
     print(f"  Scored      : vintage year")

     df = compute_status_score(df)
     print(f"  Scored      : status")

     df = compute_project_type_score(df)
     print(f"  Scored      : project type")

     df = compute_composite_score(df)
     print(f"  Scored      : composite (weighted NumPy average)")

     df = assign_grade(df)
     print(f"  Graded      : Gold / Silver / Bronze assigned")

     df = rank_within_type(df)
     print(f"  Ranked      : within each project type")

     df = select_output_columns(df)
     print(f"  Selected    : output columns")
     print("\n── Grade Distribution ───────────────────────")
     print(df["grade"].value_counts().to_string())

     print("\n── Top 5 Highest Scoring Projects ──────────")
     top5 = df.nlargest(5, "composite_score")
     [
         ["project_name", "methodology", "composite_score", "grade"]
     ]
     print(top5.to_string(index=False))
 
     print("\n── Score Statistics ─────────────────────────")
     print(df["composite_score"].describe().round(2).to_string())

     print("\nScoring complete.")
    
     return df

if __name__ == "__main__":
    run_scoring_pipeline()