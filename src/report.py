import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

GOLD_FILL   = PatternFill(fill_type="solid", fgColor="FFD700")  
SILVER_FILL = PatternFill(fill_type="solid", fgColor="C0C0C0") 
BRONZE_FILL = PatternFill(fill_type="solid", fgColor="CD7F32") 
HEADER_FILL = PatternFill(fill_type="solid", fgColor="0F6E56")  
WHITE_FILL  = PatternFill(fill_type="solid", fgColor="FFFFFF")  
ALT_FILL    = PatternFill(fill_type="solid", fgColor="F1FEF8")  


HEADER_FONT = Font(bold=True, color="FFFFFF", size=11) 
BOLD_FONT   = Font(bold=True, size=10)                  
NORMAL_FONT = Font(size=10)                             

THIN_BORDER = Border(
    left   = Side(style="thin"),
    right  = Side(style="thin"),
    top    = Side(style="thin"),
    bottom = Side(style="thin")
)

def save_dataframe_to_excel(df):
    output_path = "outputs/carbon_credit_quality_report.xlsx"
    df.to_excel(
        output_path,
        index=False,
        engine="openpyxl",
        sheet_name="Credit Scores"
    )
    return output_path

def format_header_row(ws):
    for col_num in range(1, ws.max_column + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill      = HEADER_FILL   
        cell.font      = HEADER_FONT 
        cell.border    = THIN_BORDER   
        cell.alignment = Alignment(
            horizontal="center",   
            vertical="center",    
            wrap_text=True         
        )

def format_data_rows(ws):
    for row_num in range(2, ws.max_row + 1):
        grade_col = None
        for cell in ws[1]:
            if cell.value == "grade":
                grade_col = cell.column   
                break
        grade = ws.cell(row=row_num, column=grade_col).value if grade_col else None
        if grade == "Gold":
            row_fill = GOLD_FILL
        elif grade == "Silver":
            row_fill = SILVER_FILL
        elif grade == "Bronze":
            row_fill = BRONZE_FILL
        else:
            row_fill = ALT_FILL if row_num % 2 == 0 else WHITE_FILL

        for col_num in range(1, ws.max_column + 1):

            cell = ws.cell(row=row_num, column=col_num)
            cell.fill   = row_fill
            cell.border = THIN_BORDER
            cell.font   = BOLD_FONT if grade_col and col_num == grade_col else NORMAL_FONT
            if col_num > 6:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(
                    horizontal="left",
                    vertical="center",
                    wrap_text=True  
                )


def auto_size_columns(ws):
    for col_num in range(1, ws.max_column + 1):
        col_letter = get_column_letter(col_num)
        max_length = 0  
        for cell in ws[col_letter]:
            if cell.value:
                cell_length = len(str(cell.value))
                if cell_length > max_length:
                    max_length = cell_length
        adjusted_width = min(max_length + 4, 45)
        ws.column_dimensions[col_letter].width = adjusted_width


def freeze_header_row(ws):
    ws.freeze_panes = "A2"

def add_summary_sheet(wb, df):
    ws = wb.create_sheet(title="Summary")
    total       = len(df)
    gold_count  = len(df[df["grade"] == "Gold"])
    silv_count  = len(df[df["grade"] == "Silver"])
    brnz_count  = len(df[df["grade"] == "Bronze"])
    mean_score  = round(df["composite_score"].mean(), 2)
    max_score   = round(df["composite_score"].max(), 2)
    min_score   = round(df["composite_score"].min(), 2)
    best_idx     = df["composite_score"].idxmax()
    best_project = df.loc[best_idx, "project_name"]
    best_score   = df.loc[best_idx, "composite_score"]

    summary_data = [
        ["Carbon Credit Quality Score — Summary Report", ""],
        ["", ""],
        ["Metric",                    "Value"],
        ["Total projects analysed",   total],
        ["Gold grade (score >= 70)",  gold_count],
        ["Silver grade (45–69)",      silv_count],
        ["Bronze grade (< 45)",       brnz_count],
        ["", ""],
        ["Mean composite score",      mean_score],
        ["Highest score",             max_score],
        ["Lowest score",              min_score],
        ["", ""],
        ["Best project",              best_project],
        ["Best project score",        best_score],
    ]
    for row_data in summary_data:
        ws.append(row_data)
    ws["A1"].font = Font(bold=True, size=14, color="0F6E56")
    ws["A3"].font = Font(bold=True, color="FFFFFF")
    ws["B3"].font = Font(bold=True, color="FFFFFF")
    ws["A3"].fill = HEADER_FILL
    ws["B3"].fill = HEADER_FILL
    ws["B5"].fill = GOLD_FILL
    ws["B6"].fill = SILVER_FILL
    ws["B7"].fill = BRONZE_FILL
    ws.column_dimensions["A"].width = 35
    ws.column_dimensions["B"].width = 25
def generate_report(df=None):
    if df is None:
        from src.score import run_scoring_pipeline
        df = run_scoring_pipeline()
    print("Generating Excel report...")
    output_path = save_dataframe_to_excel(df)
    print(f"  Written     : raw data to {output_path}")
    wb = load_workbook(output_path)
    ws = wb["Credit Scores"]  
    print(f"  Opened      : workbook for formatting")
    format_header_row(ws)
    print(f"  Formatted   : header row")
    format_data_rows(ws)
    print(f"  Formatted   : data rows with grade colors")
    auto_size_columns(ws)
    print(f"  Sized       : columns auto-fitted")
    freeze_header_row(ws)
    print(f"  Frozen      : header row")
    add_summary_sheet(wb, df)
    print(f"  Added       : summary sheet")
    wb.save(output_path)
    print(f"  Saved       : {output_path}")
    print(f"\nReport complete. Open outputs/carbon_credit_quality_report.xlsx")
if __name__ == "__main__":
    generate_report()