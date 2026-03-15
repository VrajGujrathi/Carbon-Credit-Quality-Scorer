import pandas as pd
df=pd.read_csv("data/raw/allprojects.csv",header=0, low_memory=False)

print("="*50)
print("SHAPE")
print("="*50)
print(f"rows:{df.shape[0]}")
print(f"columns:{df.shape[1]}")

print("\n"+"="*50)
print("COLUMN NAMES")
print("="*50)
for i,col in enumerate(df.columns):
    print(f"[{i}]{col}")

print("\n"+"="*50)
print("FIRST # ROWS")
print("="*50) 
pd.set_option("display.max_columns",None)
pd.set_option("display.width",200)
print(df.head(3))

print("\n"+"="*50)
print("MISSING VALUES(only columns that have gap)")
print("="*50)
missing=df.isnull().sum()
print(missing[missing>0])

print("\n"+"="*50)
print("UNIQUE VALUES : Status")
print("="*50)
if "Status" in df.columns:
    print(df["Status"].value_counts())
else : 
    print("Column 'Status' not found - check column name above")
print("\n"+"="*50)
print("UNIQUE VALUES : Project Type")
print("="*50)
if "Project Type" in df.columns:
    print(df["Project Type"].value_counts())
else:
    print("Column 'Project Type' not found - check column names above")    