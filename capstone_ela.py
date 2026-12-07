"""
ISM2411 Capstone - Retail Store Sales Analysis
Author: Ela Kekec
Date: December 4, 2026

Business Questions:
1. Which product categories generated the highest and lowest net revenue in 2025?
2. How did monthly net revenue change throughout 2025, and which months experienced the highest and lowest revenue?
3. Which geographical region generated the most net revenue in 2025?
4. How did net revenue change from quarter to quarter throughout 2025?

AI Disclosure:
[Describe all AI assistance received during this project.]
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

df = pd.read_csv("data/capstone_retail.csv")

print(df.shape)
print(df.head())
df.info()
print(df.isnull().sum())
print(df.describe())

# Additional data quality inspection

print("\nMissing values:")
print(df.isnull().sum())

print("\nProduct categories:")
print(df["Product Category"].value_counts(dropna=False))

print("\nRegions:")
print(df["Region"].value_counts(dropna=False))

print("\nCustomer segments:")
print(df["Customer Segment"].value_counts(dropna=False))

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nQuantity sold values:")
print(df["Quantity Sold"].value_counts().sort_index()) 

# 2. CLEAN

# Standardize column names for easier analysis
df.columns = df.columns.str.lower().str.replace(" ", "_")

print("\nUpdated column names:")
print(df.columns)


# Fix capitalization and extra spaces
df["product_category"] = df["product_category"].str.strip().str.title()

# Correct misspelled product categories
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

print("\nCleaned product categories:")
print(df["product_category"].value_counts()) 


# Convert unit prices from text to numeric values
df["unit_price"] = df["unit_price"].str.replace("$", "", regex=False)
df["unit_price"] = df["unit_price"].str.replace(",", "", regex=False).astype(float)

print("\nCleaned unit prices:")
print(df["unit_price"].head())

print("\nNumber of return records:")
print((df["unit_price"] < 0).sum()) 


# Convert order dates to a consistent date format
df["order_date"] = pd.to_datetime(
    df["order_date"], format="mixed", errors="coerce"
)

# Remove records without valid order dates
# Reason: sales cannot be assigned to a time period without a date
print("\nInvalid or missing dates:")
print(df["order_date"].isna().sum())

df = df.dropna(subset=["order_date"]) 

# Preserve sales records without inventing a region
df["region"] = df["region"].fillna("Unknown")

# Remove impossible placeholder quantities
df = df[df["quantity_sold"] != 9999].copy()

# Remove duplicate records to avoid double counting
print("\nDuplicates before removal:")
print(df.duplicated().sum())

df = df.drop_duplicates().copy()

# Replace missing quantities with the median quantity
median_quantity = df["quantity_sold"].median()

print("\nMedian quantity used:")
print(median_quantity)

df["quantity_sold"] = df["quantity_sold"].fillna(median_quantity) 

# Inspect records with zero quantities
print("\nZero quantity records:")
print(df[df["quantity_sold"] == 0].to_string(index=False))

# Verify data cleaning results
print("\nCurrent cleaned shape:")
print(df.shape)

print("\nRemaining missing values:")
print(df.isnull().sum())

print("\nRemaining duplicate rows:")
print(df.duplicated().sum())

print("\nCleaned data types:")
df.info()

print("\nCleaned descriptive statistics:")
print(df.describe())

print("\nRemaining return records:")
print((df["unit_price"] < 0).sum())

# Final data quality checks
print("\nFINAL CLEANING CHECK")

print("\nMissing values:")
print(df.isnull().sum())

print("\nDuplicate rows:")
print(df.duplicated().sum())

print("\nZero quantity records:")
print((df["quantity_sold"] == 0).sum())

print("\nRegion counts:")
print(df["region"].value_counts())

print("\nFinal dataset shape:")
print(df.shape)


# Remove records with zero quantities
# These records do not represent any units sold

df = df[df["quantity_sold"] != 0].copy()

# Keep negative unit prices because they represent returns
# Returns are included to calculate net revenue accurately

print("\nFinal number of records:")
print(len(df))

print("\nRemaining zero quantities:")
print((df["quantity_sold"] == 0).sum())

print("\nRemaining returns:")
print((df["unit_price"] < 0).sum())

print("\nRemaining missing values:")
print(df.isnull().sum())

print("\nRemaining duplicates:")
print(df.duplicated().sum())


# 3. DERIVE

# Calculate net revenue for each record
df["revenue"] = df["unit_price"] * df["quantity_sold"] 

# Extract the month from the order date
df["month"] = df["order_date"].dt.month

# Extract the quarter from the order date
df["quarter"] = df["order_date"].dt.quarter

# Verify the derived columns
print("\nDerived columns preview:")
print(df[["order_date", "unit_price", "quantity_sold",
          "revenue", "month", "quarter"]].head().to_string(index=False))

print("\nUpdated dataset shape:")
print(df.shape)

print("\nAll column names:")
print(df.columns.tolist())

# 4. DESCRIPTIVE SUMMARY

print("\nDescriptive stats (clean):")
print(df.describe())

print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# Overall business performance

print("\nTotal net revenue:")
print(round(df["revenue"].sum(), 2))

print("\nAverage net revenue per record:")
print(round(df["revenue"].mean(), 2))

print("\nGross sales revenue:")
print(round(df.loc[df["unit_price"] >= 0, "revenue"].sum(), 2))

print("\nTotal value of returns:")
print(round(abs(df.loc[df["unit_price"] < 0, "revenue"].sum()), 2))

print("\nPercentage of records representing returns:")
print(round((df["unit_price"] < 0).mean() * 100, 2)) 

# Prepare the charts folder
os.makedirs("charts", exist_ok=True)

# Set the chart appearance
sns.set_theme(style="whitegrid")

os.makedirs("charts", exist_ok=True)
sns.set_theme(style="whitegrid") 

# 5. BUSINESS 
# QUESTION 1
# Which product categories generated the highest and lowest net revenue in 2025? 

category_revenue = df.groupby("product_category")["revenue"].sum()

category_revenue = category_revenue.sort_values(ascending=False)

print("\nNet revenue by product category:")
print(category_revenue.round(2)) 

plt.figure(figsize=(10, 6))

category_revenue.plot(kind="barh", color="steelblue")

plt.gca().invert_yaxis()

plt.title("Net Revenue by Product Category in 2025")
plt.xlabel("Net Revenue ($)")
plt.ylabel("Product Category")

plt.ticklabel_format(style="plain", axis="x")
plt.tight_layout()

plt.savefig("charts/question1_category_revenue.png",
            dpi=150, bbox_inches="tight")

plt.show()
plt.close()  

# Electronics generated the highest net revenue at $823,584.22,
# while Toys generated the lowest net revenue at $48,773.52.

# Question 2: Seasonal Sales Trends
# How did monthly net revenue change throughout 2025,
# and which months experienced the highest and lowest revenue? 

monthly_revenue = df.groupby("month")["revenue"].sum()

monthly_revenue = monthly_revenue.sort_index()

print("\nMonthly net revenue:")
print(monthly_revenue.round(2))

plt.figure(figsize=(10, 6))

plt.plot(monthly_revenue.index, monthly_revenue.values,
         marker="o", color="steelblue", linewidth=2)

plt.title("Monthly Net Revenue in 2025")
plt.xlabel("Month")
plt.ylabel("Net Revenue ($)")

plt.xticks(range(1, 13),
           ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])

plt.ticklabel_format(style="plain", axis="y")
plt.grid(True, alpha=0.3)
plt.tight_layout()

plt.savefig("charts/question2_monthly_revenue.png",
            dpi=150, bbox_inches="tight")

plt.show()
plt.close() 

# December generated the highest monthly net revenue, while
# January generated the lowest, with revenue increasing
# significantly during the final three months of 2025.

# Question 3: Regional Performance
# Which geographical region generated the most net revenue in 2025? 

regional_revenue = df.groupby("region")["revenue"].sum()

regional_revenue = regional_revenue.sort_values(ascending=False)

print("\nNet revenue by region:")
print(regional_revenue.round(2))

plt.figure(figsize=(10, 6))

regional_revenue.plot(kind="bar", color="steelblue")

plt.title("Net Revenue by Region in 2025")
plt.xlabel("Region")
plt.ylabel("Net Revenue ($)")

plt.xticks(rotation=0)
plt.ticklabel_format(style="plain", axis="y")
plt.tight_layout()

plt.savefig("charts/question3_regional_revenue.png",
            dpi=150, bbox_inches="tight")

plt.show()
plt.close()  

# The South generated the highest net revenue at $603,476.87,
# while the East generated the lowest net revenue among
# known regions at $343,310.11.

# Question 4: Quarterly Performance
# How did net revenue change from quarter to quarter throughout 2025?

quarterly_revenue = df.groupby("quarter")["revenue"].sum()

quarterly_revenue = quarterly_revenue.sort_index()

print("\nNet revenue by quarter:")
print(quarterly_revenue.round(2))

quarterly_growth = quarterly_revenue.pct_change() * 100

print("\nQuarterly revenue growth (%):")
print(quarterly_growth.round(2))

plt.figure(figsize=(10, 6))

quarterly_revenue.plot(kind="bar", color="steelblue")

plt.title("Quarterly Net Revenue in 2025")
plt.xlabel("Quarter")
plt.ylabel("Net Revenue ($)")

plt.xticks(range(len(quarterly_revenue)),
           ["Q" + str(q) for q in quarterly_revenue.index],
           rotation=0)

plt.ticklabel_format(style="plain", axis="y")
plt.tight_layout()

plt.savefig("charts/question4_quarterly_revenue.png",
            dpi=150, bbox_inches="tight")

plt.show()
plt.close() 

# Net revenue increased overall throughout 2025, with the
# fourth quarter generating the highest net revenue.

# EXPORT CLEANED DATASET

df.to_csv("data/clean_data.csv", index=False)

print("\nCleaned dataset successfully exported.")
print("Final dataset shape:", df.shape)

print("\nCAPSTONE ANALYSIS COMPLETE")