import re
import numpy as np
import pandas as pd

# 1. تحميل البيانات المتسخة
df = pd.read_csv("Uncleaned glassdoor dataset.csv")

# 2. حذف عمود index الزائد
if "index" in df.columns:
  df = df.drop(columns=["index"])

# 3. إزالة التكرارات
df = df.drop_duplicates()


# 4. تنظيف عمود Salary Estimate واستخراج الحد الأدنى والأعلى والمتوسط (بالألف)
def parse_salary(val):
  if pd.isna(val):
    return np.nan, np.nan, np.nan
  s = str(val).split("(")[0]
  nums = re.findall(r"(\d+(?:\.\d+)?)", s)
  if len(nums) >= 2:
    low, high = float(nums[0]), float(nums[1])
    return low, high, (low + high) / 2.0
  return np.nan, np.nan, np.nan


salaries = df["Salary Estimate"].apply(parse_salary)
df["Min_Salary_K"] = [x[0] for x in salaries]
df["Max_Salary_K"] = [x[1] for x in salaries]
df["Avg_Salary_K"] = [x[2] for x in salaries]

# 5. تنظيف اسم الشركة من السطر الجديد والتقييم المدمج معه
df["Company Name"] = (
    df["Company Name"].astype(str).apply(lambda x: x.split("\n")[0].strip())
)

# 6. معالجة القيم -1 و -1.0
df["Rating"] = df["Rating"].replace(-1.0, np.nan)
df["Founded"] = df["Founded"].replace(-1, np.nan)

text_cols = [
    "Size",
    "Type of ownership",
    "Industry",
    "Sector",
    "Revenue",
    "Competitors",
    "Headquarters",
    "Location",
]
for col in text_cols:
  if col in df.columns:
    df[col] = df[col].replace(["-1", -1], "Unknown")

# 7. تبسيط نصوص الحجم والإيرادات
df["Size"] = df["Size"].astype(str).str.replace(" employees", "", regex=False).str.strip()
df["Revenue"] = df["Revenue"].astype(str).str.replace(" (USD)", "", regex=False).str.strip()

# 8. حفظ الملف النظيف
df.to_csv("Cleaned_glassdoor_dataset.csv", index=False)
print("Done! Cleaned rows:", len(df))