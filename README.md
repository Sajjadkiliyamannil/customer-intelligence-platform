# Customer Intelligence Platform

**Live dashboard:** https://sajjad-customer-segments.streamlit.app/

An interactive customer segmentation project on the Olist Brazilian e-commerce dataset, built with Python, scikit-learn, Plotly and Streamlit.

## Problem
Olist has about 93,000 delivered-order customers, and 97% of them bought only once. Classic RFM segmentation alone does not separate them well, so this project adds review score, delivery time and payment behavior to find actionable groups.

## Approach
1. Merged 5 tables (customers, orders, items, payments, reviews) into one customer-order table.
2. Built features per unique customer: recency, frequency, monetary value, average review, delivery days, installments.
3. Log-transformed skewed features and standardized them.
4. Clustered with KMeans. Compared K=2 to 10 using the elbow method and silhouette score, and chose K=5 for business usefulness.
5. Named and profiled each segment, then built an interactive Streamlit dashboard.

## Segments
| Segment | Customers | Revenue share | Notes |
|---|---|---|---|
| Big-Ticket Installment Buyers | 22% | 43% | R$272 average spend, about 6.5 installments |
| Happy New Customers | 31% | 18% | Recent, satisfied, low spend |
| Lapsing Low-Spenders | 30% | 18% | About a year since last purchase |
| Unhappy - Late Delivery | 14% | 15% | About 21 days delivery, 1.5 star reviews |
| Loyal Repeat Buyers | 3% | 5.5% | Only group with repeat purchases |

## Key findings
- 22% of customers generate 43% of revenue.
- Slow delivery drives bad reviews: the unhappy segment waits about 21 days versus about 7 for happy customers.
- Across states, longer average delivery goes with lower review scores. RJ and BA have lower reviews than their delivery times alone would predict.
- Only 3% of customers ever buy twice, so repeat purchase is the biggest growth opportunity.

## Recommended actions
1. Protect Big-Ticket buyers with installment offers and premium support.
2. Reduce delivery times in high-complaint states and contact customers with delayed orders.
3. Win back lapsing customers with time-limited discounts.
4. Offer happy new customers a second-purchase coupon.

## Dashboard
![Overview](assets/overview.png)
![Segment fingerprints](assets/radar.png)
![Geography](assets/geography.png)
![3D explorer](assets/3d.png)

## Repeat purchase model
Can the first order predict who will buy again within 180 days?

- 55,907 customers had a full 180 days to return. Only 3.1% did.
- Logistic regression and gradient boosting both reached ROC-AUC of about 0.57 to 0.58 (random = 0.50). A bootstrap 95% range for logistic regression is 0.55 to 0.61.
- The 10% of customers ranked most likely to repeat bought again about 1.4x to 2.1x as often as the average customer (95% range).
- The strongest signals were number of installments, order value and delivery time. These are associations in a weak model, not proven causes.

**Takeaway:** first-order data gives a modest but real signal. It can help rank customers for a retention campaign, but it cannot predict individual customers reliably. Better prediction would need browsing, marketing and product data that Olist does not provide.

## Run it yourself
Download the Olist dataset from Kaggle and place the CSV files in data/raw, run the notebooks 01 to 04 in order, then start the dashboard with:

    streamlit run app/dashboard.py

## Tech stack
Python, pandas, NumPy, scikit-learn, Plotly, Streamlit, Jupyter

Built by Sajjad Kiliyamannil
