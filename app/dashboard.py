import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="Customer Intelligence Platform", page_icon="📊", layout="wide")


ROOT = Path(__file__).resolve().parent.parent

@st.cache_data
def load():
    return pd.read_csv(ROOT / "outputs" / "customer_segments_named.csv")

df = load()

COLORS = {"Unhappy – Late Delivery": "#FF6B6B",
          "Happy New Customers": "#00B894",
          "Loyal Repeat Buyers": "#FDCB6E",
          "Big-Ticket Installment Buyers": "#6C5CE7",
          "Lapsing Low-Spenders": "#74B9FF"}

st.title("📊 Customer Intelligence Platform")
st.caption("Olist e-commerce · KMeans segmentation (K=5) · RFM + review, delivery and payment behavior")
# ---------- Sidebar filters ----------
def title(text):
    st.sidebar.markdown(
        f"<div style='background:#2D3436;color:white;padding:6px 12px;"
        f"border-radius:8px;font-weight:600;margin:14px 0 6px 0'>{text}</div>",
        unsafe_allow_html=True)

def clear_all(prefix, options):
    for o in options:
        st.session_state[prefix + o] = False

def init(prefix, options):
    for o in options:
        st.session_state.setdefault(prefix + o, False)

st.sidebar.header("Filters")
st.sidebar.markdown("""
<div style="background:#EEF1F6;border-left:4px solid #2D3436;border-radius:8px;
            padding:10px 12px;font-size:14px;line-height:1.7;color:#2D3436;">
<b>How to use</b><br>
☐ &nbsp;Nothing ticked → <b>all customers</b><br>
☑ &nbsp;Tick a box → <b>only that item</b><br>
↺ &nbsp;<b>Clear</b> → back to all
</div>
""", unsafe_allow_html=True)

# Segment
all_segs = sorted(df["segment"].unique())
init("g_seg_", all_segs)
title("Segment")
st.sidebar.button("Clear", key="g_seg_clear", on_click=clear_all, args=("g_seg_", all_segs))
segs = [s for s in all_segs if st.sidebar.checkbox(s, key="g_seg_" + s)] or all_segs

# State (scrollable box)
all_states = sorted(df["state"].unique())
init("g_st_", all_states)
title("State")
st.sidebar.button("Clear", key="g_st_clear", on_click=clear_all, args=("g_st_", all_states))
with st.sidebar.container(height=260):
    states = [s for s in all_states if st.checkbox(s, key="g_st_" + s)] or all_states

# Payment method
all_pay = sorted(df["main_payment"].unique())
init("g_pay_", all_pay)
title("Payment method")
st.sidebar.button("Clear", key="g_pay_clear", on_click=clear_all, args=("g_pay_", all_pay))
pays = [p for p in all_pay if st.sidebar.checkbox(p, key="g_pay_" + p)] or all_pay

f = df[df["segment"].isin(segs) & df["state"].isin(states) & df["main_payment"].isin(pays)]

if f.empty:
    st.warning("No customers match these filters.")
    st.stop()

# ---------- KPIs ----------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Customers", f"{len(f):,}")
k2.metric("Revenue", f"R$ {f['monetary'].sum():,.0f}")
k3.metric("Avg spend", f"R$ {f['monetary'].mean():,.0f}")
k4.metric("Avg review", f"{f['avg_review'].mean():.2f} ★")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Overview", "Segment profiles", "Geography", "Explorer & Insights", "Retention & Repeat"])

# ---------- Tab 1: Overview ----------
with tab1:
    s = f.groupby("segment").agg(customers=("customer_unique_id", "count"),
                                 revenue=("monetary", "sum"),
                                 avg_review=("avg_review", "mean"),
                                 avg_delivery=("avg_delivery_days", "mean")).reset_index()
    s["cust_share"] = s["customers"] / s["customers"].sum() * 100
    s["rev_share"] = s["revenue"] / s["revenue"].sum() * 100
    s = s.sort_values("revenue", ascending=False).reset_index(drop=True)
    order = list(s["segment"])
    seg_colors = [COLORS[x] for x in order]

    top = s.iloc[0]
    st.markdown(f"**{top['segment']}** make up {top['cust_share']:.0f}% of customers but {top['rev_share']:.0f}% of revenue.")
    lo = s.loc[s["avg_review"].idxmin()]
    slow = s.loc[s["avg_delivery"].idxmax()]
    st.markdown(f"Lowest average review: **{lo['segment']}** ({lo['avg_review']:.2f} stars). Longest average delivery: **{slow['segment']}** ({slow['avg_delivery']:.0f} days).")

    m1, m2 = st.columns(2)

    figA = go.Figure()
    figA.add_bar(y=s["segment"], x=s["cust_share"], orientation="h", marker_color="#B2BEC3",
                 text=s["cust_share"].round(1).astype(str) + "%", textposition="outside")
    figA.add_bar(y=s["segment"], x=s["rev_share"], orientation="h", marker_color=seg_colors,
                 text=s["rev_share"].round(1).astype(str) + "%", textposition="outside")
    figA.update_layout(barmode="group", title=dict(text="Customers vs revenue", font_size=16),
                       height=360, margin=dict(t=60, b=20, l=10, r=30), showlegend=False)
    figA.update_yaxes(categoryorder="array", categoryarray=order[::-1], title=None)
    figA.update_xaxes(ticksuffix="%", range=[0, max(s["cust_share"].max(), s["rev_share"].max()) * 1.25])
    m1.plotly_chart(figA, use_container_width=True)
    m1.caption("Grey bar = share of customers. Coloured bar = share of revenue.")

    label_pos = {"Big-Ticket Installment Buyers": "top center",
                 "Lapsing Low-Spenders": "middle right",
                 "Loyal Repeat Buyers": "bottom center"}
    figB = go.Figure()
    for _, r in s.iterrows():
        figB.add_trace(go.Scatter(
            x=[r["avg_delivery"]], y=[r["avg_review"]], mode="markers+text",
            text=[r["segment"].split(" ")[0]], textposition=label_pos.get(r["segment"], "top center"),
            customdata=[[r["segment"], int(r["customers"])]],
            hovertemplate="<b>%{customdata[0]}</b><br>Customers: %{customdata[1]:,}<br>Average delivery: %{x:.1f} days<br>Average review: %{y:.2f}<extra></extra>",
            marker=dict(size=[int(r["customers"])], sizemode="area",
                        sizeref=2.0 * float(s["customers"].max()) / (48.0 ** 2), sizemin=10,
                        color=COLORS[r["segment"]], opacity=0.75, line=dict(width=1.5, color="white"))))
    figB.update_layout(title=dict(text="Delivery time vs review score", font_size=16),
                       height=360, margin=dict(t=60, b=40, l=10, r=30), showlegend=False)
    figB.update_xaxes(title="Average delivery time (days)",
                      range=[max(0, s["avg_delivery"].min() - 3), s["avg_delivery"].max() + 3])
    figB.update_yaxes(title="Average review score", range=[1, 5.9])
    m2.plotly_chart(figB, use_container_width=True)
    m2.caption("Bubble size = number of customers. Further right = longer delivery, lower = lower reviews. Hover for details.")

    n1, n2 = st.columns(2)
    pm = f.copy()
    pm["payment"] = pm["main_payment"].replace({"debit_card": "other", "voucher": "other", "unknown": "other"})
    mix = pd.crosstab(pm["segment"], pm["payment"], normalize="index") * 100
    cols = [c for c in ["credit_card", "boleto", "other"] if c in mix.columns]
    mix = mix.reindex(index=order)[cols]
    mix.columns = [c.replace("_", " ").capitalize() for c in cols]
    figD = px.imshow(mix.round(0), aspect="auto", color_continuous_scale="Blues", zmin=0, zmax=100)
    figD.update_traces(texttemplate="%{z:.0f}%")
    figD.update_layout(title=dict(text="How each segment pays (% of its customers)", font_size=16),
                       height=330, margin=dict(t=60, b=50, l=10, r=30), coloraxis_showscale=False)
    figD.update_xaxes(side="bottom", title=None)
    figD.update_yaxes(title=None)
    n1.plotly_chart(figD, use_container_width=True)

    tbl = s[["segment", "customers", "rev_share", "avg_review", "avg_delivery"]].copy()
    tbl.columns = ["Segment", "Customers", "Revenue share %", "Avg review", "Avg delivery (days)"]
    tbl["Revenue share %"] = tbl["Revenue share %"].round(1)
    tbl["Avg review"] = tbl["Avg review"].round(2)
    tbl["Avg delivery (days)"] = tbl["Avg delivery (days)"].round(1)
    n2.markdown("**Segment numbers**")
    n2.dataframe(tbl, width="stretch", hide_index=True)


# ---------- Tab 2: Segment profiles ----------
with tab2:
    cols = ["recency", "frequency", "monetary", "avg_review", "avg_delivery_days", "avg_installments"]
    means_all = df.groupby("segment")[cols].mean()
    norm = (means_all - means_all.min()) / (means_all.max() - means_all.min())
    fig = go.Figure()
    for seg in [x for x in norm.index if x in segs]:
        v = norm.loc[seg].tolist()
        fig.add_trace(go.Scatterpolar(r=v + v[:1], theta=cols + cols[:1], fill="toself",
                                      name=seg, line_color=COLORS[seg], opacity=0.6))
    fig.update_layout(title="Segment fingerprints (0 = lowest segment, 1 = highest)", height=600)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Segment profiles")
    prof = f.groupby("segment").agg(
        customers=("customer_unique_id", "count"),
        avg_spend=("monetary", "mean"),
        avg_review=("avg_review", "mean"),
        delivery_days=("avg_delivery_days", "mean"),
        recency_days=("recency", "mean"),
        installments=("avg_installments", "mean")).round(2)
    st.dataframe(prof, width="stretch")

# ---------- Tab 3: Geography ----------
with tab3:
    n = st.slider("Number of top states (by customers)", 5, 27, 10)
    top = f["state"].value_counts().head(n).index
    sub = f[f["state"].isin(top)]
    ct = (pd.crosstab(sub["state"], sub["segment"], normalize="index") * 100).reset_index()
    long = ct.melt(id_vars="state", var_name="segment", value_name="percent")
    st.plotly_chart(px.bar(long, x="state", y="percent", color="segment",
                           color_discrete_map=COLORS,
                           title="Segment mix by state (% of each state's customers)"),
                    use_container_width=True)

    d = f.groupby("state").agg(customers=("customer_unique_id", "count"),
                               avg_delivery_days=("avg_delivery_days", "mean"),
                               avg_review=("avg_review", "mean")).reset_index()
    d = d[d["customers"] >= 200]
    if not d.empty:
        fig = px.scatter(d, x="avg_delivery_days", y="avg_review", size="customers",
                         text="state",
                         title="Delivery time vs review score by state (states with 200+ customers)")
        fig.update_traces(textposition="top center")
        st.plotly_chart(fig, use_container_width=True)

# ---------- Tab 4: Explorer & Insights ----------
with tab4:
    npts = st.slider("Points to plot in 3D", 1000, 10000, 5000, 500)
    sample = f.sample(min(npts, len(f)), random_state=42)
    fig = px.scatter_3d(sample, x="recency", y="monetary", z="avg_review", color="segment",
                        color_discrete_map=COLORS, log_y=True, opacity=0.7,
                        title="Interactive 3D customer view")
    fig.update_traces(marker_size=3)
    fig.update_layout(height=650)
    st.plotly_chart(fig, use_container_width=True)

    st.download_button("⬇️ Download filtered customers (CSV)",
                       f.to_csv(index=False).encode("utf-8"),
                       "filtered_customers.csv", "text/csv")

    st.subheader("Key findings")
    st.markdown("""
- **Big-Ticket Installment Buyers** are 22% of customers but **43% of revenue**: high spend, mostly credit card, about 6.5 installments.
- **Unhappy – Late Delivery** customers (14%) waited about 21 days versus about 7 for happy customers, and rated about 1.5 stars. Roughly R$2.0M of revenue sits in this group.
- **Lapsing Low-Spenders** (30%) have not purchased in about a year: a large win-back pool.
- **Loyal Repeat Buyers** are only 3% of customers; just 3% of all customers ever buy twice.
""")
    st.subheader("Recommended actions")
    st.markdown("""
1. **Protect Big-Ticket buyers** with installment offers, early access and premium support.
2. **Fix delivery in high-complaint states** and proactively contact customers with delayed orders.
3. **Win back Lapsing customers** with time-limited discounts.
4. **Turn Happy New Customers into repeat buyers** with a second-purchase coupon.
""")

# ---------- Tab 5: Retention & Repeat ----------
with tab5:
    st.caption("This tab covers all 93,358 customers and does not change with the sidebar filters.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Repeat customers", "2,801 (3.0%)")
    m2.metric("Repeaters: 2nd order same day", "30.5%")
    m3.metric("Repeaters: 2nd order same month", "41.7%")
    m4.metric("Median days to 2nd order", "28")

    heat = pd.read_csv(ROOT / "outputs" / "cohort_retention_matrix.csv", index_col=0)
    heat = heat.dropna(how="all")
    fig = px.imshow(heat, text_auto=True, aspect="auto", color_continuous_scale="Viridis",
                    labels=dict(x="Months after first order", y="Cohort (month of first order)",
                                color="% of cohort"),
                    title="Cohort retention: % of customers who ordered again")
    fig.update_layout(height=620, coloraxis_colorbar=dict(title="% of cohort", ticksuffix="%"))
    fig.update_traces(text=[["" if pd.isna(v) else f"{v:.2f}%" for v in row] for row in heat.values],
                      texttemplate="%{text}", hoverongaps=False,
                      hovertemplate="Cohort %{y}<br>Month %{x}<br>%{z:.2f}% ordered again<extra></extra>")
    fig.update_yaxes(type="category")
    fig.update_xaxes(type="category")
    st.plotly_chart(fig, use_container_width=True)
    st.caption("Each cell is the percentage of that month's first-time customers who ordered again in that later month. For example, 0.28% means about 3 in every 1,000 customers. Early cohorts are small, so a single cell can rest on just 1 to 5 customers and is noisy.")

    avg = pd.read_csv(ROOT / "outputs" / "cohort_retention_avg.csv")
    fig2 = px.bar(avg, x="months_after_first_order", y="retention_pct",
                  labels={"retention_pct": "% ordering again that month",
                          "months_after_first_order": "Months after first order"},
                  title="Average retention by month (all cohorts)")
    fig2.update_xaxes(dtick=1)
    fig2.update_yaxes(ticksuffix="%")
    fig2.update_traces(texttemplate="%{y:.2f}%", textposition="outside", cliponaxis=False)
    fig2.update_layout(margin=dict(t=60))
    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Customer value in the first 180 days")
    st.caption("Based on the 55,907 customers whose first order is at least 180 days before the end of the data, so repeat counts differ from the 2,801 above.")
    val = pd.read_csv(ROOT / "outputs" / "customer_value_summary.csv", index_col=0)
    st.dataframe(val, width="stretch")

    st.subheader("What this means")
    st.markdown("""
- Only about 0.5% of customers order again the next month, falling to about 0.2% a month by month 5.
- 41.7% of repeat customers placed the second order in the same month as the first, and 30.5% on the same day. These may be split baskets, not loyalty.
- Repeat customers spent BRL 257 in their first 180 days versus BRL 136 for one-time customers, but they are only 3.1% of customers in this analysis.
- The repeat-purchase model barely beats random guessing: ROC-AUC 0.58 for any second order and 0.55 for an order on a later day. For the stricter target the top-decile lift range (0.8x to 1.6x) includes 1.0, so the model cannot reliably pick out likely repeaters.
""")
