import matplotlib

matplotlib.use("Agg")  # draw straight to a file, no window needed

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import StrMethodFormatter

CSV_PATH = "kamp-live-orders-sample.csv"
CHART_PATH = "report.png"

EASTERN = "America/New_York"
STREAM_START = pd.Timestamp("2026-11-14 19:00", tz=EASTERN)
STREAM_END = pd.Timestamp("2026-11-14 22:00", tz=EASTERN)
BLOCK = "10min"

STATUSES = ["completed", "cancelled", "refunded"]


def parse_timestamp(text):
    text = text.strip()
    if "T" in text:
        timestamp = pd.Timestamp(text)
    else:
        # One row looks like 11/14/2026 08:47 PM
        timestamp = pd.to_datetime(text, format="%m/%d/%Y %I:%M %p")
        timestamp = timestamp.tz_localize(EASTERN)
    return timestamp.tz_convert(EASTERN)


def load_and_clean(path=CSV_PATH):
    orders = pd.read_csv(path, dtype=str)

    # duplicate ID's most likely errors
    orders = orders.drop_duplicates()

    # checking if TEST order
    is_test = orders["order_id"].str.contains("TEST") | orders[
        "product_name"
    ].str.contains("TEST ORDER")
    orders = orders[~is_test]

    # cleans variants of statuses and price string differences ($ or no $)
    orders["status"] = orders["status"].str.strip().str.lower()
    orders["unit_price"] = orders["unit_price"].str.replace("$", "", regex=False)
    orders["unit_price"] = pd.to_numeric(orders["unit_price"])
    orders["discount"] = pd.to_numeric(orders["discount"])

    # assuming worst case for missing quantities
    orders = orders[orders["qty"].notna()]
    orders["qty"] = pd.to_numeric(orders["qty"]).astype(int)

    # mixed timestamp formats (KO-11300) are all converted to Eastern time.
    orders["timestamp"] = orders["timestamp"].apply(parse_timestamp)

    # check for only valid orders within the possible time stamp
    in_stream = (orders["timestamp"] >= STREAM_START) & (
        orders["timestamp"] < STREAM_END
    )
    orders = orders[in_stream]

    # the discount should be taken off the order total not per item
    # (every discount is exactly 10%, 15% or 25% of qty * unit_price).
    orders["revenue"] = orders["qty"] * orders["unit_price"] - orders["discount"]

    return orders.reset_index(drop=True)


def completed_only(orders):
    return orders[orders["status"] == "completed"]


def sales_by_block(orders):
    all_blocks = pd.date_range(STREAM_START, STREAM_END, freq=BLOCK, inclusive="left")

    orders = orders.copy()
    orders["block_start"] = orders["timestamp"].dt.floor(BLOCK)

    completed = completed_only(orders)
    revenue = completed.groupby("block_start")["revenue"].sum()
    revenue = revenue.reindex(all_blocks, fill_value=0.0)

    counts = orders.groupby(["block_start", "status"]).size().unstack(fill_value=0)
    counts = counts.reindex(index=all_blocks, columns=STATUSES, fill_value=0)

    table = pd.DataFrame({"revenue": revenue.round(2)})
    for status in STATUSES:
        table[status + "_orders"] = counts[status]
    table.index.name = "block_start"
    return table


def top_products(orders, n=3):
    completed = completed_only(orders)
    by_product = completed.groupby(["product_id", "product_name"]).agg(
        revenue=("revenue", "sum"),
        units_sold=("qty", "sum"),
    )
    by_product["revenue"] = by_product["revenue"].round(2)
    by_product = by_product.sort_values("revenue", ascending=False)
    return by_product.head(n).reset_index()


def status_summary(orders):
    summary = orders.groupby("status").agg(
        orders=("order_id", "count"),
        order_value=("revenue", "sum"),
    )
    summary = summary.reindex(STATUSES, fill_value=0)
    summary["order_value"] = summary["order_value"].round(2)
    summary["share_of_orders"] = (summary["orders"] / summary["orders"].sum()).round(3)
    return summary


def make_chart(blocks, path=CHART_PATH):
    labels = [block.strftime("%I:%M").lstrip("0") for block in blocks.index]

    fig, ax = plt.subplots(figsize=(10, 4.5), dpi=150)
    ax.bar(labels, blocks["revenue"], width=0.75, color="#257de0")

    peak_position = blocks["revenue"].values.argmax()
    peak_value = blocks["revenue"].iloc[peak_position]
    ax.annotate(
        f"${peak_value:,.0f}",
        xy=(peak_position, peak_value),
        xytext=(0, 4),
        textcoords="offset points",
        ha="center",
        fontsize=9,
        color="#191919",
    )

    ax.set_title(
        "Completed revenue per 10-min block, from Nov 14 2026 LIVE stream",
        loc="left",
        fontsize=12,
        color="#000000",
    )
    ax.set_xlabel("Block start (PM, Eastern)", color="#666666")
    ax.yaxis.set_major_formatter(StrMethodFormatter("${x:,.0f}"))
    ax.tick_params(colors="#666666", labelsize=8)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ["top", "right", "left"]:
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")

    fig.text(
        0.01,
        0.01,
        "Completed orders only; cancelled and refunded orders are excluded. "
        "Revenue = total sale (qty x unit price) - order discount",
        fontsize=8,
        color="#6E6D6D",
    )
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main():
    orders = load_and_clean()
    blocks = sales_by_block(orders)

    print("Sales per 10-minute block (Eastern):")
    print(blocks.to_string())
    print()
    print(f"Total completed revenue: ${blocks['revenue'].sum():,.2f}")
    print()
    print("Top 3 products:")
    print(top_products(orders).to_string(index=False))
    print()
    print("Orders by status:")
    print(status_summary(orders).to_string())

    make_chart(blocks)
    print()
    print(f"Chart saved to {CHART_PATH}")


if __name__ == "__main__":
    main()
