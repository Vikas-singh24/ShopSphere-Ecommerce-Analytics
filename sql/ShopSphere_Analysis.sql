
-- ============================================================
-- PROJECT: ShopSphere E-Commerce Analytics
-- DATABASE: shopsphere_db
-- TOOL: MySQL
-- ANALYSIS PERIOD: January 2024 - December 2025
-- BUSINESS RULE: Only Delivered orders count as completed sales
-- ============================================================

USE shopsphere_db;


-- ============================================================
-- 1. DATA VERIFICATION
-- ============================================================

-- Check total records in all tables
SELECT 'customers' AS table_name, COUNT(*) AS total_records FROM customers
UNION ALL
SELECT 'orders', COUNT(*) FROM orders
UNION ALL
SELECT 'order_items', COUNT(*) FROM order_items
UNION ALL
SELECT 'products', COUNT(*) FROM products;

-- Check order status distribution
SELECT
    order_status,
    COUNT(*) AS total_orders
FROM orders
GROUP BY order_status;

-- Check discount range
SELECT
    MIN(discount_pct) AS minimum_discount,
    MAX(discount_pct) AS maximum_discount
FROM orders;

-- Check order date range
SELECT
    MIN(order_date) AS first_order,
    MAX(order_date) AS last_order
FROM orders;


-- ============================================================
-- 2. OVERALL DELIVERED SALES KPIs
-- ============================================================

SELECT
    COUNT(DISTINCT o.order_id) AS delivered_orders,
    COUNT(DISTINCT o.customer_id) AS delivered_customers,
    COUNT(oi.order_item_id) AS delivered_order_items,
    SUM(oi.quantity) AS total_quantity,

    ROUND(SUM(oi.quantity * oi.unit_price), 2) AS gross_sales,

    ROUND(SUM(
        oi.quantity * oi.unit_price * o.discount_pct
    ), 2) AS total_discount,

    ROUND(SUM(
        oi.quantity * oi.unit_price * (1 - o.discount_pct)
    ), 2) AS net_sales,

    ROUND(SUM(
        oi.quantity * oi.unit_cost
    ), 2) AS total_cost,

    ROUND(SUM(
        oi.quantity * oi.unit_price * (1 - o.discount_pct)
        - oi.quantity * oi.unit_cost
    ), 2) AS gross_profit,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        )
        /
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
        ) * 100,
        2
    ) AS profit_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
WHERE o.order_status = 'Delivered';


-- ============================================================
-- 3. CATEGORY PERFORMANCE ANALYSIS
-- ============================================================

SELECT
    p.category,
    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.quantity) AS total_quantity,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        )
        /
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)) * 100,
        2
    ) AS profit_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN products p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'Delivered'
GROUP BY p.category
ORDER BY net_sales DESC;


-- ============================================================
-- 4. REGIONAL SALES ANALYSIS
-- ============================================================

SELECT
    c.region,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_id) AS total_customers,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        )
        /
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)) * 100,
        2
    ) AS profit_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN customers c
    ON o.customer_id = c.customer_id

WHERE o.order_status = 'Delivered'
GROUP BY c.region
ORDER BY net_sales DESC;


-- ============================================================
-- 5. CUSTOMER SEGMENT ANALYSIS
-- ============================================================

SELECT
    c.customer_segment,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_id) AS total_customers,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        )
        /
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)) * 100,
        2
    ) AS profit_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN customers c
    ON o.customer_id = c.customer_id

WHERE o.order_status = 'Delivered'
GROUP BY c.customer_segment
ORDER BY net_sales DESC;


-- ============================================================
-- 6. DISCOUNT IMPACT ON PROFITABILITY
-- ============================================================

SELECT
    CASE
        WHEN o.discount_pct = 0 THEN 'No Discount'
        WHEN o.discount_pct <= 0.05 THEN 'Low (1-5%)'
        WHEN o.discount_pct <= 0.10 THEN 'Medium (6-10%)'
        ELSE 'High (>10%)'
    END AS discount_band,

    COUNT(DISTINCT o.order_id) AS total_orders,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        )
        /
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)) * 100,
        2
    ) AS profit_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Delivered'
GROUP BY discount_band
ORDER BY
    CASE discount_band
        WHEN 'No Discount' THEN 1
        WHEN 'Low (1-5%)' THEN 2
        WHEN 'Medium (6-10%)' THEN 3
        WHEN 'High (>10%)' THEN 4
    END;


-- ============================================================
-- 7. TOP 10 PRODUCTS BY NET SALES
-- ============================================================

SELECT
    p.product_id,
    p.product_name,
    p.category,

    SUM(oi.quantity) AS total_quantity,
    COUNT(DISTINCT o.order_id) AS total_orders,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id
JOIN products p
    ON oi.product_id = p.product_id

WHERE o.order_status = 'Delivered'

GROUP BY
    p.product_id,
    p.product_name,
    p.category

ORDER BY net_sales DESC
LIMIT 10;


-- ============================================================
-- 8. MONTHLY SALES TREND ANALYSIS
-- ============================================================

SELECT
    YEAR(o.order_date) AS sales_year,
    MONTH(o.order_date) AS sales_month,
    DATE_FORMAT(o.order_date, '%Y-%m') AS month,

    COUNT(DISTINCT o.order_id) AS total_orders,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Delivered'

GROUP BY
    YEAR(o.order_date),
    MONTH(o.order_date),
    DATE_FORMAT(o.order_date, '%Y-%m')

ORDER BY sales_year, sales_month;


-- ============================================================
-- 9. PAYMENT METHOD ANALYSIS
-- ============================================================

SELECT
    o.payment_method,
    COUNT(DISTINCT o.order_id) AS total_orders,
    COUNT(DISTINCT o.customer_id) AS total_customers,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        )
        /
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)) * 100,
        2
    ) AS profit_margin_pct

FROM orders o
JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Delivered'
GROUP BY o.payment_method
ORDER BY net_sales DESC;


-- ============================================================
-- 10. TOP 10 CUSTOMERS BY NET SALES
-- ============================================================

SELECT
    c.customer_id,
    c.customer_name,
    c.city,
    c.region,
    c.customer_segment,

    COUNT(DISTINCT o.order_id) AS total_orders,
    SUM(oi.quantity) AS total_quantity,

    ROUND(
        SUM(oi.quantity * oi.unit_price * (1 - o.discount_pct)), 2
    ) AS net_sales,

    ROUND(
        SUM(
            oi.quantity * oi.unit_price * (1 - o.discount_pct)
            - oi.quantity * oi.unit_cost
        ), 2
    ) AS gross_profit

FROM customers c
JOIN orders o
    ON c.customer_id = o.customer_id
JOIN order_items oi
    ON o.order_id = oi.order_id

WHERE o.order_status = 'Delivered'

GROUP BY
    c.customer_id,
    c.customer_name,
    c.city,
    c.region,
    c.customer_segment

ORDER BY net_sales DESC
LIMIT 10;


-- ============================================================
-- 11. REPEAT VS ONE-TIME CUSTOMER ANALYSIS
-- ============================================================

SELECT
    CASE
        WHEN customer_orders = 1 THEN 'One-Time Customer'
        ELSE 'Repeat Customer'
    END AS customer_type,

    COUNT(*) AS total_customers,
    SUM(customer_orders) AS total_orders,

    ROUND(
        AVG(customer_orders), 2
    ) AS avg_orders_per_customer

FROM (
    SELECT
        o.customer_id,
        COUNT(DISTINCT o.order_id) AS customer_orders
    FROM orders o
    WHERE o.order_status = 'Delivered'
    GROUP BY o.customer_id
) AS customer_summary

GROUP BY customer_type
ORDER BY total_customers DESC;


-- ============================================================
-- END OF SHOPSPHERE SQL ANALYSIS
-- ============================================================

