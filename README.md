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

## SQL analysis
Nine business queries on the same data, loaded into SQLite and written in plain SQL (joins, CTEs, window functions such as LAG, RANK and SUM OVER). All queries are in `sql/olist_queries.sql`, with results in `06_sql_analysis.ipynb`.

- Monthly revenue grew from R$112K (Jan 2017) to about R$0.85M to R$0.98M a month since Jan 2018, then levelled off. The Nov 2017 spike (+52%) is likely Black Friday.
- 8% of orders arrive late and average 2.57 stars versus 4.29 for on-time orders. Orders taking 22+ days average 3.12 stars.
- 76.9% of orders are paid by credit card (3.5 installments on average). Seller revenue is spread out: the top 10 sellers hold about 13% of the total.
- The repeat customer rate is 3.0% (2,801 of 93,358), which matches the Python analysis.

Notes: revenue is item price only (no freight) for delivered orders. Payment shares add to more than 100% because an order can use several payment methods.

## Dashboard
![Overview](assets/overview.png)

*Overview: 22% of customers generate 43% of revenue, and the segment with the slowest deliveries has the lowest reviews.*

![Segment fingerprints](assets/radar.png)

*Segment profiles: how the 5 customer segments differ on spend, frequency, recency, reviews, delivery time and installments.*

![Geography](assets/geography.png)

*Geography: the mix of segments in each state.*

![Retention and repeat](assets/retention.png)

*Retention: only 3% of customers order again, and about 30% of those repeat customers do so on the same day.*

## Repeat purchase model
Can the first order predict who will buy again within 180 days? Two versions of the target were tested (see `05_repeat_purchase_model.ipynb`).

- 55,907 customers had a full 180 days to return. 3.12% placed a second order, but 36.7% of those repeaters (639 customers) only ordered again on the same day. These are probably split baskets, not loyalty, so a stricter target (an order on a later day) was also tested: 1.97% of customers (1,103).
- Any second order: ROC-AUC 0.58 (95% range 0.55 to 0.61), top-decile lift 1.4x to 2.1x.
- Order on a later day: ROC-AUC 0.55 (95% range 0.52 to 0.59), top-decile lift 0.8x to 1.6x. The lift range includes 1.0, so there is no reliable evidence that the top-ranked customers repeat more often than average.
- For the stricter target, order value and delivery time were the strongest signals. Installments, the top signal for the first target, lost most of its weight.

**Takeaway:** first-order data barely predicts real repeat purchases, and the first result was partly an effect of same-day orders. The model should not be used to target individual customers. Better prediction would need browsing, marketing and product data that Olist does not provide.

## Cohort retention and customer value
Customers were grouped by the month of their first order (Jan 2017 to Aug 2018) and followed for up to 12 months. See `07_cohort_clv.ipynb`.

- Only 0.48% of customers order again the following month, and about 0.2% a month from month 5 onwards. No month averages above 0.5%.
- 2,801 customers ordered more than once. 41.7% of them placed the second order in the same calendar month as the first, and 30.5% on the same day. Many of these may be split baskets (several sellers in one purchase) and not loyalty. The data cannot confirm this. The median time to a second order is 28 days.
- In their first 180 days, repeat customers spent R$257 versus R$136 for one-time customers (1.9x), but they are only 3.1% of customers and 5.7% of revenue.
- Predictive lifetime value models (BG/NBD and similar) need repeat behavior to learn from, so they were not used. Single cells in the cohort heatmap rest on very few customers and are noisy.
- The repeat purchase model tests both the original and a stricter later-day target (see above).

## Run it yourself
Download the Olist dataset from Kaggle and place the CSV files in data/raw, run the notebooks 01 to 04 in order, then start the dashboard with:

    streamlit run app/dashboard.py

## Tech stack
Python, pandas, NumPy, scikit-learn, Plotly, Streamlit, Jupyter

Built by Sajjad Kiliyamannil
