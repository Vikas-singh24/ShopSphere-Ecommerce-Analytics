# ShopSphere – E-Commerce Data Analytics

An end-to-end E-Commerce Data Analytics project using **MySQL, Python, Excel, and Power BI** to analyze sales performance, customer behavior, product performance, and business profitability.

## Project Overview

ShopSphere is a fictional e-commerce business analytics project. The objective is to transform raw business data into meaningful insights that can support better business decisions.

The project follows an end-to-end analytics workflow, starting with data validation and SQL analysis, followed by Python-based data analysis, Excel reporting, and an interactive Power BI dashboard.

**Important:** Sales and profitability KPIs are calculated using delivered orders only. Returned and cancelled orders are excluded from completed-sales analysis.

## Tools & Technologies

- **MySQL:** Data storage, SQL queries, joins, and analysis
- **Python:** Data cleaning, transformation, exploratory data analysis, and visualization
- **Pandas & NumPy:** Data manipulation and numerical calculations
- **Matplotlib & Seaborn:** Data visualization
- **Excel:** PivotTables, charts, slicers, and interactive reporting
- **Power BI:** Interactive dashboard and business intelligence

## Dataset Overview

The project uses a synthetic e-commerce dataset containing four CSV files:

| Dataset | Records |
|---|---:|
| Customers | 350 |
| Orders | 1,200 |
| Order Items | 2,122 |
| Products | 24 |

The merged master dataset contains **2,122 order-item records**.

## Analysis Workflow

1. **MySQL:** Imported datasets, explored tables, performed SQL queries, joins, and business analysis.
2. **Python:** Validated data, checked missing values and duplicates, merged datasets, calculated business metrics, and performed EDA.
3. **Excel:** Created PivotTables, charts, slicers, and an interactive dashboard.
4. **Power BI:** Built a multi-page interactive dashboard with KPIs, charts, slicers, and page navigation.

## Key Business Metrics

The following results are based on delivered orders:

| KPI | Result |
|---|---:|
| Delivered Orders | 777 |
| Delivered Order Items | 1,390 |
| Net Sales | ₹1,65,87,162.90 |
| Gross Profit | ₹51,22,880.20 |
| Profit Margin | 30.88% |

## Key Business Insights

- **Electronics** generated the highest category net sales.
- **Clothing** achieved the highest category profit margin.
- The **West region** recorded the highest regional profit margin.
- The **Consumer segment** contributed the highest net sales.
- Orders with higher discounts showed lower profitability margins.

## Python Visualizations

Python was used to create 13 visualizations using Matplotlib and Seaborn.

### Monthly Net Sales Trend

![Monthly Sales Trend](visualizations/01_monthly_sales_trend.png)

### Net Sales by Product Category

![Category Sales](visualizations/02_category_sales.png)

### Top 10 Products by Net Sales

![Top Products](visualizations/04_top_10_products.png)

### Profit Margin by Discount Band

![Discount Profit Margin](visualizations/07_discount_profit_margin.png)

### Monthly Net Sales Heatmap

![Monthly Sales Heatmap](visualizations/11_monthly_sales_heatmap.png)

See the [visualizations folder](visualizations/) for all 13 charts.

## Power BI Dashboard

The Power BI report contains three analytical pages:

- **Sales Overview:** Sales KPIs, monthly trends, category and regional performance, and order status.
- **Product & Customer Analysis:** Product performance, customer analysis, and customer segments.
- **Profit & Performance Analysis:** Profitability, discount analysis, and business performance.

## Project Structure

```text
ShopSphere-Ecommerce-Analytics/
│
├── visualizations/
│   ├── 01_monthly_sales_trend.png
│   ├── 02_category_sales.png
│   └── ... (13 charts)
│
├── README.md
│
└── Additional project files
```

## Project Objective

This project demonstrates practical data analytics skills, including data preparation, SQL analysis, exploratory data analysis, business KPI calculation, data visualization, and dashboard development.

**Project Status:** Completed
