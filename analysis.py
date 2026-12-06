import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from pathlib import Path
import seaborn as sns
#Define the data folder
DATA_DIR = Path("data")

# Folder to save Python visualizations
CHART_DIR = Path("visualizations")
CHART_DIR.mkdir(exist_ok=True)
def save_chart(filename):
    plt.savefig(
        CHART_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )
    plt.show()
    plt.close()
#Load all four CSV files
customers = pd.read_csv(DATA_DIR / "customers.csv")
orders = pd.read_csv(DATA_DIR / "orders.csv")
order_items = pd.read_csv(DATA_DIR / "order_items.csv")
products = pd.read_csv(DATA_DIR / "products.csv")

#Display dataset size
print("CUSTOMERS:", customers.shape)
print("ORDERS:", orders.shape )
print("ORDER ITEMS:", order_items.shape)
print("PRODUCTS:", products.shape)

#Inspect column names and data types
print("\n---  ORDERS INFO ---")
orders.info()

#Display first five orders
print("\n--- MISSING VALUES ---")
for name , df in {
    "customers" : customers,
    "orders" : orders,
    "order_items" : order_items,
    "products" : products
}.items() :
    print(f"\n{name}:")
    print(df.isnull().sum())

# 1. Check duplicate rows
datasets = {
    "customers": customers,
    "orders" : orders,
    "order_items": order_items,
    "products": products
}

print("\n--- DUPLICATE ROW CHECK ---")

for name, df in datasets.items():
    print(f"{name}: {df.duplicated().sum()} duplicate rows")

# Check duplicate primary IDs
print("\n--- DUPLICATE ID CHECK ---")
print("Customer Ids:", customers["customer_id"].duplicated().sum())
print("Order IDs:",orders["order_id"].duplicated().sum())
print("Order Item IDs:", order_items["order_item_id"].duplicated().sum())
print("Product IDs:", products["product_id"].duplicated().sum())

# 2. Convert data columns to datetime
orders["order_date"] = pd.to_datetime(
    orders["order_date"], errors="coerce"
)
customers["signup_date"]  = pd.to_datetime(
    customers["signup_date"], errors="coerce"
)
print("\n--- DATE VALIDATION ---")
print("Invalid order dates:", orders["order_date"].isna().sum())
print("Invalid signup dates:", customers["signup_date"].isna().sum())

print("\nOrder date range:")
print(orders["order_date"].min(),"to", orders["order_date"].max())

# 3. Validate numerical values
print("\n--- NUMERICAL VALIDATION ---")

print("Orders with negative discounts:",
      (orders["discount_pct"] < 0).sum())

print("Orders with discounts above 100%",
      (orders["discount_pct"] > 1).sum())

print("Order items with quantity <=0:",
      (order_items["quantity"] <= 0).sum())

print("Order items with negative prices:",
      (order_items["unit_price"] < 0).sum())

print("Order items with negative costs:",
      (order_items["unit_cost"]<0).sum())

# 4. Validate foreign keys
print("\n--- RELATIONSHIP VALIDATION ---")

print(
    "Order with unknown customers:",
    (~orders["customer_id"].isin(customers["customer_id"])).sum()
)

print(
    "Order items with unknown orders:",
    (~order_items["order_id"].isin(orders["order_id"])).sum()
)

print(
    "Order items with unknown products:",
    (~order_items["product_id"].isin(products["product_id"])).sum()
)

##############################################################################

# LESSON 4: BUILD THE MASTER DATASET

# Merge orders with customer information
sales = orders.merge(
    customers,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

# Add order-item details
sales = sales.merge(
    order_items,
    on="order_id",
    how="left",
    validate="one_to_many"
)

# Add product details
sales = sales.merge(
    products[["product_id","product_name","category"]],
    on="product_id",
    how="left",
    validate="many_to_one"
)

# Check the final dataset
print("\n--- MASTER DATASET ---")
print("Shape:",sales.shape)
print("\nCoulmns:")
print(sales.columns.tolist())

print("\nFirst 5 rows:")
print(sales.head())

print("\nMissing values after merging:")
print(sales.isnull().sum().sum())

#################################################

# LESSON 5: CALCULATE BUSINESS METRICS

# Calculate sales and profit
sales["gross_sales"]= sales["quantity"] * sales["unit_price"]

sales["discount_amount"] = (
    sales["gross_sales"] * sales["discount_pct"]
)

sales["net_sales"] = (
    sales["gross_sales"] - sales["discount_amount"]
)

sales["product_cost"] = (
    sales["quantity"] * sales["unit_cost"]
)

sales["gross_profit"] = (
    sales["net_sales"] - sales["product_cost"]
)

# Calculate profit margin safely
sales["profit_margin_pct"] = (
    sales["gross_profit"]
    .div(sales["net_sales"].where(sales["net_sales"] != 0))
    .mul(100)
)

print("\n--- CALCULATED COLUMNS ---")

columns_to_show = [
    "order_id",
    "product_name",
    "quantity",
    "unit_price",
    "discount_amount",
    "net_sales",
    "product_cost",
    "gross_profit",
    "profit_margin_pct"
]

print(sales[columns_to_show].head(10).round(2))

#OVERALL KPIs: DELIVERED ORDERS ONLY

delivered = sales[sales["order_status"].eq("Delivered")].copy()

total_gross_sales = delivered["gross_sales"].sum()
total_discount = delivered["discount_amount"].sum()
total_net_sales = delivered["net_sales"].sum()
total_product_cost = delivered["product_cost"].sum()
total_gross_profit = delivered["gross_profit"].sum()

profit_margin = (
    total_gross_profit / total_net_sales * 100
    if total_net_sales != 0 else 0
)

unique_orders = delivered["order_id"].nunique()

print("\n--- SHOPSHERE DELIVERED SALES KPIs ---")
print(f"Delivered order items: {len(delivered):,}")
print(f"Unique delivered orders: {unique_orders:,}")
print(f"Gross Sales: ₹{total_gross_sales:,.2f} ")
print(f"Discount Amount: ₹{total_discount:,.2f}")
print(f"Net Sales: ₹{total_net_sales:,.2f}")
print(f"Product Cost: ₹{total_product_cost:,.2f}")
print(f"Gross Profit: ₹{total_gross_profit:,.2f}")
print(f"Profit Margin: {profit_margin:.2f}%")

##########################################################

# LESSON 6A: CATEGORY ANALYSIS

category_analysis = (
    delivered.groupby("category")
    .agg(
        net_sales=("net_sales","sum"),
        gross_profit=("gross_profit","sum"),
        product_cost=("product_cost","sum"),
        quantity_sold=("quantity","sum"),
        order_count=("order_id","nunique")
    )
    .reset_index()
)

category_analysis["profit_margin_pct"] = (
    category_analysis["gross_profit"]
    / category_analysis["net_sales"] * 100
)

category_analysis = category_analysis.sort_values(
    "net_sales", ascending=False
)

print("\n--- SALES BY CATEGORY ---")
print(category_analysis.round(2).to_string(index=False))

##########################################################

# LESSON 6B : REGIONAL ANALYSIS

regional_analysis = (
    delivered.groupby('region')
    .agg(
        net_sales=("net_sales","sum"),
        gross_profit=("gross_profit","sum"),
        order_count=("order_id","nunique"),
        unique_customers=("customer_id","nunique")
    )
    .reset_index()
)

regional_analysis["profit_margin_pct"] = (
    regional_analysis["gross_profit"]
    / regional_analysis["net_sales"] * 100
)

regional_analysis = regional_analysis.sort_values(
    "net_sales", ascending=False
)

print("\n--- SALES BY REGION ---")
print(regional_analysis.round(2).to_string(index=False))

#LESSON 7A: CUSTOMER SEGMENT ANALYSIS

segment_analysis = (
    delivered.groupby("customer_segment")
    .agg(
        net_sales= ("net_sales", "sum"),
        gross_profit =("gross_profit","sum"),
        order_count=("order_id","nunique"),
        unique_customers=("customer_id","nunique")
    )
    .reset_index()
    )
segment_analysis["profile_margin_pct"]= (
    segment_analysis["gross_profit"]
    / segment_analysis["net_sales"] * 100
)

segment_analysis = segment_analysis.sort_values(
    "net_sales",ascending=False
)

print("\n--- CUSTOMER SEGMENT ANALYSIS ---")
print(segment_analysis.round(2).to_string(index=False))

# LESSON 7B: DISCOUNT ANALYSIS

def classify_discount(discount):
    if discount == 0:
        return "No Discount"
    elif discount <= 0.05:
        return "Low (1-5%)"
    elif discount <= 0.10:
        return "Medium (6-10%)"
    else:
        return "High (>10%)"

delivered["discount_band"] = (
    delivered["discount_pct"].apply(classify_discount)
)

discount_analysis = (
    delivered.groupby("discount_band")
    .agg(
        net_sales=("net_sales","sum"),
        gross_profit=("gross_profit","sum"),
        order_count=("order_id","nunique")

    )
    .reset_index()
)

discount_analysis["profit_margin_pct"] = (
    discount_analysis["gross_profit"]
    / discount_analysis["net_sales"] * 100
)

# Display discount bands in a meaningful order
discount_order = [
    "No Discount",
    "Low (1-5%)",
    "Medium (6-10%)",
    "High (>10%)"
]

discount_analysis["discount_band"] = pd.Categorical(
    discount_analysis["discount_band"],
    categories=discount_order,
    ordered=True
)

discount_analysis = discount_analysis.sort_values("discount_band")

print("\n--- DISCOUNT ANALYSIS ---")
print(discount_analysis.round(2).to_string(index= False))

# LESSON 8A: PRODUCT PERFORMANCE ANALYSIS

product_analysis = (
    delivered.groupby(["product_id", "product_name", "category"])
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum"),
        quantity_sold=("quantity", "sum"),
        order_count=("order_id", "nunique"),
        unique_customers=("customer_id", "nunique")
    )
    .reset_index()
)

product_analysis["profit_margin_pct"] = (
    product_analysis["gross_profit"]
    / product_analysis["net_sales"] * 100
)

product_analysis = product_analysis.sort_values(
    "net_sales", ascending=False
)

print("\n--- PRODUCT PERFORMANCE ANALYSIS ---")
print(product_analysis.round(2).to_string(index=False))

# LESSON 8B: MONTHLY SALES TREND

delivered["sales_month"] = (
    delivered["order_date"].dt.to_period("M").astype(str)
)

monthly_analysis = (
    delivered.groupby("sales_month")
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum"),
        order_count=("order_id", "nunique"),
        quantity_sold=("quantity", "sum")
    )
    .reset_index()
)

monthly_analysis["profit_margin_pct"] = (
    monthly_analysis["gross_profit"]
    / monthly_analysis["net_sales"] * 100
)

monthly_analysis["sales_growth_pct"] = (
    monthly_analysis["net_sales"].pct_change() * 100
)

print("\n--- MONTHLY SALES TREND ---")
print(monthly_analysis.round(2).to_string(index=False))

# LESSON 9A: ORDER STATUS ANALYSIS

status_analysis = (
    orders.groupby("order_status")
    .agg(
        order_count=("order_id", "nunique"),
        unique_customers=("customer_id", "nunique")
    )
    .reset_index()
)

status_analysis["order_percentage"] = (
    status_analysis["order_count"]
    / orders["order_id"].nunique() * 100
)

print("\n--- ORDER STATUS ANALYSIS ---")
print(status_analysis.round(2).to_string(index=False))

# LESSON 9B: PAYMENT METHOD ANALYSIS

payment_analysis = (
    delivered.groupby("payment_method")
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum"),
        order_count=("order_id", "nunique"),
        unique_customers=("customer_id", "nunique")
    )
    .reset_index()
)

payment_analysis["profit_margin_pct"] = (
    payment_analysis["gross_profit"]
    / payment_analysis["net_sales"] * 100
)

payment_analysis = payment_analysis.sort_values(
    "net_sales", ascending=False
)

print("\n--- PAYMENT METHOD ANALYSIS ---")
print(payment_analysis.round(2).to_string(index=False))

# LESSON 10A: CUSTOMER LEVEL SUMMARY

customer_analysis = (
    delivered.groupby(
        ["customer_id", "customer_name", "customer_segment", "region"]
    )
    .agg(
        net_sales=("net_sales", "sum"),
        gross_profit=("gross_profit", "sum"),
        order_count=("order_id", "nunique"),
        quantity_purchased=("quantity", "sum")
    )
    .reset_index()
)

customer_analysis["profit_margin_pct"] = (
    customer_analysis["gross_profit"]
    / customer_analysis["net_sales"] * 100
)

print("\n--- CUSTOMER LEVEL SUMMARY ---")
print(customer_analysis.round(2).head(10).to_string(index=False))

# TOP 10 CUSTOMERS BY NET SALES

top_customers_sales = customer_analysis.sort_values(
    "net_sales", ascending=False
).head(10)

print("\n--- TOP 10 CUSTOMERS BY SALES ---")
print(top_customers_sales.round(2).to_string(index=False))

# TOP 10 CUSTOMERS BY GROSS PROFIT

top_customers_profit = customer_analysis.sort_values(
    "gross_profit", ascending=False
).head(10)

print("\n--- TOP 10 CUSTOMERS BY PROFIT ---")
print(top_customers_profit.round(2).to_string(index=False))

# REPEAT CUSTOMER ANALYSIS

total_customers = customer_analysis["customer_id"].nunique()

repeat_customers = customer_analysis[
    customer_analysis["order_count"] >= 2
]

repeat_customer_count = repeat_customers["customer_id"].nunique()

one_time_customers = total_customers - repeat_customer_count

repeat_customer_percentage = (
    repeat_customer_count / total_customers * 100
)

print("\n--- REPEAT CUSTOMER ANALYSIS ---")
print("Total Customers:", total_customers)
print("Repeat Customers:", repeat_customer_count)
print("One-Time Customers:", one_time_customers)
print("Repeat Customer Percentage:", round(repeat_customer_percentage, 2), "%")

# AVERAGE SALES PER CUSTOMER

total_customer_sales = customer_analysis["net_sales"].sum()

average_sales_per_customer = (
    total_customer_sales / total_customers
)

average_orders_per_customer = (
    customer_analysis["order_count"].sum() / total_customers
)

print("\n--- CUSTOMER SALES METRICS ---")
print("Total Customer Sales: ₹", round(total_customer_sales, 2))
print("Average Sales Per Customer: ₹", round(average_sales_per_customer, 2))
print("Average Delivered Orders Per Customer:", round(average_orders_per_customer, 2))

# LESSON 11A: MONTHLY SALES LINE CHART

plt.figure(figsize=(12, 6))

plt.plot(
    monthly_analysis["sales_month"],
    monthly_analysis["net_sales"],
    marker="o",
    linewidth=2,
    label="Net Sales"
)

plt.title("Monthly Net Sales Trend (2024-2025)")
plt.xlabel("Month")
plt.ylabel("Net Sales (₹)")

plt.xticks(rotation=45)
plt.grid(True)
plt.legend()

plt.tight_layout()
save_chart("01_monthly_sales_trend.png")



# LESSON 11B: CATEGORY SALES BAR CHART



plt.figure(figsize=(10, 6))

plt.bar(
    category_analysis["category"],
    category_analysis["net_sales"],
    width=0.6
)

plt.title("Net Sales by Product Category", fontsize=14)
plt.xlabel("Product Category")
plt.ylabel("Net Sales (₹)")

# Display Y-axis values in lakhs
plt.gca().yaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"₹{x/100000:.1f}L")
)

plt.xticks(rotation=20)
plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("02_category_sales.png")

# LESSON 11C: REGIONAL SALES BAR CHART

plt.figure(figsize=(10, 6))

plt.bar(
    regional_analysis["region"],
    regional_analysis["net_sales"],
    width=0.6
)

plt.title("Net Sales by Region", fontsize=14)
plt.xlabel("Region")
plt.ylabel("Net Sales (₹)")

# Display values in lakhs
plt.gca().yaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"₹{x/100000:.1f}L")
)

plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("03_regional_sales.png")

# LESSON 11D: TOP 10 PRODUCTS BY NET SALES

top_10_products = product_analysis.sort_values(
    "net_sales", ascending=False
).head(10)

plt.figure(figsize=(12, 7))

plt.barh(
    top_10_products["product_name"],
    top_10_products["net_sales"]
)

plt.title("Top 10 Products by Net Sales", fontsize=14)
plt.xlabel("Net Sales (₹)")
plt.ylabel("Product Name")

# Display values in lakhs
plt.gca().xaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"₹{x/100000:.1f}L")
)

# Show highest sales at the top
plt.gca().invert_yaxis()

plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("04_top_10_products.png")

# LESSON 11E: PROFIT MARGIN BY CATEGORY

category_margin = category_analysis.sort_values(
    "profit_margin_pct", ascending=False
)

plt.figure(figsize=(10, 6))

plt.bar(
    category_margin["category"],
    category_margin["profit_margin_pct"],
    width=0.6
)

plt.title("Profit Margin by Product Category", fontsize=14)
plt.xlabel("Product Category")
plt.ylabel("Profit Margin (%)")

# Display percentage labels on bars
for i, value in enumerate(category_margin["profit_margin_pct"]):
    plt.text(
        i,
        value + 0.5,
        f"{value:.2f}%",
        ha="center"
    )

plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("05_category_profit_margin.png")

# LESSON 11F: CUSTOMER SEGMENT SALES CHART

segment_sales = segment_analysis.sort_values(
    "net_sales", ascending=False
)

plt.figure(figsize=(9, 6))

plt.bar(
    segment_sales["customer_segment"],
    segment_sales["net_sales"],
    width=0.6
)

plt.title("Net Sales by Customer Segment", fontsize=14)
plt.xlabel("Customer Segment")
plt.ylabel("Net Sales (₹)")

# Display values in lakhs
plt.gca().yaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"₹{x/100000:.1f}L")
)

# Display values above the bars
for i, value in enumerate(segment_sales["net_sales"]):
    plt.text(
        i,
        value + 100000,
        f"₹{value/100000:.2f}L",
        ha="center"
    )

plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("06_customer_segment_sales.png")


# LESSON 11G: DISCOUNT VS PROFIT MARGIN

discount_chart = discount_analysis.sort_values(
    "profit_margin_pct", ascending=False
)

plt.figure(figsize=(10, 6))

plt.bar(
    discount_chart["discount_band"].astype(str),
    discount_chart["profit_margin_pct"],
    width=0.6
)

plt.title("Profit Margin by Discount Band", fontsize=14)
plt.xlabel("Discount Band")
plt.ylabel("Profit Margin (%)")

# Display percentage labels above bars
for i, value in enumerate(discount_chart["profit_margin_pct"]):
    plt.text(
        i,
        value + 0.5,
        f"{value:.2f}%",
        ha="center"
    )

plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("07_discount_profit_margin.png")


# LESSON 11H: ORDER STATUS PIE CHART

plt.figure(figsize=(8,8))

plt.pie(
    status_analysis["order_count"],
    labels=status_analysis["order_status"],
    autopct="%1.1f%%",
    startangle=90,
    counterclock=False
)

plt.title("Order Status Distribution",fontsize=14)

plt.tight_layout()
save_chart("08_order_status_distribution.png")

# LESSON 11I: TOP 10 CUSTOMERS BY NET SALES

top_10_customers = customer_analysis.sort_values(
    "net_sales", ascending=False
).head(10)

plt.figure(figsize=(12, 7))

plt.barh(
    top_10_customers["customer_name"],
    top_10_customers["net_sales"]
)

plt.title("Top 10 Customers by Net Sales", fontsize=14)
plt.xlabel("Net Sales (₹)")
plt.ylabel("Customer Name")

# Display values in lakhs
plt.gca().xaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"₹{x/100000:.1f}L")
)

# Highest sales customer at the top
plt.gca().invert_yaxis()

plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("09_top_10_customers.png")

# LESSON 11J: GROSS PROFIT BY PRODUCT CATEGORY

category_profit = category_analysis.sort_values(
    "gross_profit", ascending=False
)

plt.figure(figsize=(10, 6))

plt.bar(
    category_profit["category"],
    category_profit["gross_profit"],
    width=0.6
)

plt.title("Gross Profit by Product Category", fontsize=14)
plt.xlabel("Product Category")
plt.ylabel("Gross Profit (₹)")

# Display values in lakhs
plt.gca().yaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"₹{x/100000:.1f}L")
)

# Show profit values above bars
for i, value in enumerate(category_profit["gross_profit"]):
    plt.text(
        i,
        value + 50000,
        f"₹{value/100000:.2f}L",
        ha="center"
    )

plt.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("10_category_gross_profit.png")

# LESSON 12B: MONTHLY SALES HEATMAP

delivered["year"] = delivered["order_date"].dt.year
delivered["month"] = delivered["order_date"].dt.month

monthly_heatmap_data = delivered.pivot_table(
    index="year",
    columns="month",
    values="net_sales",
    aggfunc="sum"
)

plt.figure(figsize=(14, 5))

sns.heatmap(
    monthly_heatmap_data,
    annot=True,
    fmt=".0f",
    cmap="YlOrRd",
    linewidths=0.5
)

plt.title("Monthly Net Sales Heatmap", fontsize=14)
plt.xlabel("Month")
plt.ylabel("Year")

plt.xticks(
    ticks=range(12),
    labels=[
        "Jan", "Feb", "Mar", "Apr", "May", "Jun",
        "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
    ]
)

plt.tight_layout()
save_chart("11_monthly_sales_heatmap.png")

# LESSON 12C: CORRELATION HEATMAP

numeric_columns = [
    "quantity",
    "unit_price",
    "discount_pct",
    "gross_sales",
    "discount_amount",
    "net_sales",
    "product_cost",
    "gross_profit"
]

correlation_matrix = delivered[numeric_columns].corr()

plt.figure(figsize=(12, 8))

sns.heatmap(
    correlation_matrix,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    center=0,
    linewidths=0.5
)

plt.title("Correlation Heatmap of Sales Variables", fontsize=14)

plt.tight_layout()
save_chart("12_correlation_heatmap.png")

# LESSON 12D: NET SALES BOX PLOT

plt.figure(figsize=(10, 6))

sns.boxplot(
    x=delivered["net_sales"],
    showfliers=True
)

plt.title("Distribution of Net Sales", fontsize=14)
plt.xlabel("Net Sales (₹)")

plt.gca().xaxis.set_major_formatter(
    ticker.FuncFormatter(lambda x, pos: f"₹{x:,.0f}")
)

plt.grid(axis="x", linestyle="--", alpha=0.5)

plt.tight_layout()
save_chart("13_net_sales_boxplot.png")

# ==========================================
# LESSON 13: EXPORT ANALYSIS RESULTS
# ==========================================

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

print("\nExporting analysis results...")

# Export cleaned datasets

sales.to_csv(OUTPUT_DIR / "sales_master.csv", index=False)

delivered.to_csv(OUTPUT_DIR / "delivered_sales.csv", index=False)

# Export analysis tables

category_analysis.to_csv(OUTPUT_DIR / "category_analysis.csv", index=False)

regional_analysis.to_csv(OUTPUT_DIR / "regional_analysis.csv", index=False)

segment_analysis.to_csv(OUTPUT_DIR / "segment_analysis.csv", index=False)

discount_analysis.to_csv(OUTPUT_DIR / "discount_analysis.csv", index=False)

product_analysis.to_csv(OUTPUT_DIR / "product_analysis.csv", index=False)

monthly_analysis.to_csv(OUTPUT_DIR / "monthly_analysis.csv", index=False)

status_analysis.to_csv(OUTPUT_DIR / "status_analysis.csv", index=False)

payment_analysis.to_csv(OUTPUT_DIR / "payment_analysis.csv", index=False)

customer_analysis.to_csv(OUTPUT_DIR / "customer_analysis.csv", index=False)

print("\nAll files exported successfully!")

print("Output folder:", OUTPUT_DIR.resolve())

# ==========================================
# LESSON 14: EXPORT TO EXCEL WORKBOOK
# ==========================================

excel_file = OUTPUT_DIR / "ShopSphere_Analysis_Results.xlsx"

with pd.ExcelWriter(excel_file, engine="openpyxl") as writer:

    sales.to_excel(writer, sheet_name="Sales Master", index=False)

    delivered.to_excel(writer, sheet_name="Delivered Sales", index=False)

    category_analysis.to_excel(writer, sheet_name="Category", index=False)

    regional_analysis.to_excel(writer, sheet_name="Regional", index=False)

    segment_analysis.to_excel(writer, sheet_name="Segment", index=False)

    discount_analysis.to_excel(writer, sheet_name="Discount", index=False)

    product_analysis.to_excel(writer, sheet_name="Products", index=False)

    monthly_analysis.to_excel(writer, sheet_name="Monthly", index=False)

    status_analysis.to_excel(writer, sheet_name="Order Status", index=False)

    payment_analysis.to_excel(writer, sheet_name="Payment", index=False)

    customer_analysis.to_excel(writer, sheet_name="Customers", index=False)


print("\nExcel workbook created successfully!")
print("File location:", excel_file.resolve())