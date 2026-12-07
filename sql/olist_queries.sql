-- name: 1. Monthly revenue and orders (delivered orders, Jan 2017 to Aug 2018)
SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
       COUNT(DISTINCT o.order_id) AS orders,
       ROUND(SUM(oi.price), 0) AS revenue
FROM orders o
JOIN order_items oi ON oi.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY month
HAVING month BETWEEN '2017-01' AND '2018-08'
ORDER BY month;

-- name: 2. Month-over-month revenue growth (window function LAG)
WITH monthly AS (
    SELECT strftime('%Y-%m', o.order_purchase_timestamp) AS month,
           SUM(oi.price) AS revenue
    FROM orders o
    JOIN order_items oi ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY month
    HAVING month BETWEEN '2017-01' AND '2018-08'
)
SELECT month,
       ROUND(revenue, 0) AS revenue,
       ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY month))
             / LAG(revenue) OVER (ORDER BY month), 1) AS growth_pct
FROM monthly
ORDER BY month;

-- name: 3. Top 10 product categories by revenue
SELECT COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
       COUNT(DISTINCT oi.order_id) AS orders,
       ROUND(SUM(oi.price), 0) AS revenue
FROM order_items oi
JOIN orders o ON o.order_id = oi.order_id AND o.order_status = 'delivered'
JOIN products p ON p.product_id = oi.product_id
LEFT JOIN translation t ON t.product_category_name = p.product_category_name
GROUP BY category
ORDER BY revenue DESC
LIMIT 10;

-- name: 4. Revenue and average review score by state (top 10 by revenue)
WITH order_rev AS (
    SELECT order_id, SUM(price) AS revenue FROM order_items GROUP BY order_id
), order_score AS (
    SELECT order_id, AVG(review_score) AS score FROM reviews GROUP BY order_id
)
SELECT c.customer_state AS state,
       COUNT(*) AS orders,
       ROUND(SUM(r.revenue), 0) AS revenue,
       ROUND(AVG(s.score), 2) AS avg_review
FROM orders o
JOIN customers c ON c.customer_id = o.customer_id
JOIN order_rev r ON r.order_id = o.order_id
LEFT JOIN order_score s ON s.order_id = o.order_id
WHERE o.order_status = 'delivered'
GROUP BY state
ORDER BY revenue DESC
LIMIT 10;

-- name: 5. Repeat customer rate
WITH cust_orders AS (
    SELECT c.customer_unique_id AS uid, COUNT(DISTINCT o.order_id) AS n
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY uid
)
SELECT COUNT(*) AS customers,
       SUM(n > 1) AS repeat_customers,
       ROUND(100.0 * SUM(n > 1) / COUNT(*), 2) AS repeat_pct
FROM cust_orders;

-- name: 6. Late vs on-time delivery: effect on review score
WITH order_score AS (
    SELECT order_id, AVG(review_score) AS score FROM reviews GROUP BY order_id
)
SELECT CASE WHEN o.order_delivered_customer_date > o.order_estimated_delivery_date
            THEN 'Late' ELSE 'On time' END AS delivery,
       COUNT(*) AS orders,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(AVG(s.score), 2) AS avg_review
FROM orders o
JOIN order_score s ON s.order_id = o.order_id
WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
GROUP BY delivery;

-- name: 7. Review score by delivery time
WITH d AS (
    SELECT o.order_id,
           julianday(o.order_delivered_customer_date) - julianday(o.order_purchase_timestamp) AS days
    FROM orders o
    WHERE o.order_status = 'delivered' AND o.order_delivered_customer_date IS NOT NULL
), order_score AS (
    SELECT order_id, AVG(review_score) AS score FROM reviews GROUP BY order_id
)
SELECT CASE WHEN d.days <= 7 THEN '1. 0-7 days'
            WHEN d.days <= 14 THEN '2. 8-14 days'
            WHEN d.days <= 21 THEN '3. 15-21 days'
            ELSE '4. 22+ days' END AS delivery_time,
       COUNT(*) AS orders,
       ROUND(AVG(s.score), 2) AS avg_review
FROM d
JOIN order_score s ON s.order_id = d.order_id
GROUP BY delivery_time
ORDER BY delivery_time;

-- name: 8. Payment methods: share, installments and average payment
SELECT payment_type,
       COUNT(DISTINCT order_id) AS orders,
       ROUND(100.0 * COUNT(DISTINCT order_id) / (SELECT COUNT(DISTINCT order_id) FROM payments), 1) AS share_pct,
       ROUND(AVG(payment_installments), 1) AS avg_installments,
       ROUND(AVG(payment_value), 0) AS avg_payment
FROM payments
GROUP BY payment_type
ORDER BY orders DESC;

-- name: 9. Top 10 sellers by revenue (RANK and share of total)
WITH s AS (
    SELECT oi.seller_id, sl.seller_state,
           SUM(oi.price) AS revenue,
           COUNT(DISTINCT oi.order_id) AS orders
    FROM order_items oi
    JOIN orders o ON o.order_id = oi.order_id AND o.order_status = 'delivered'
    JOIN sellers sl ON sl.seller_id = oi.seller_id
    GROUP BY oi.seller_id
)
SELECT RANK() OVER (ORDER BY revenue DESC) AS rank,
       seller_id, seller_state, orders,
       ROUND(revenue, 0) AS revenue,
       ROUND(100.0 * revenue / SUM(revenue) OVER (), 2) AS share_pct
FROM s
ORDER BY rank
LIMIT 10;
