import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("orders.csv")

# -----------------------
# BEST SELLERS
# -----------------------
best = df.groupby("product")["quantity"].sum().sort_values(ascending=False)

plt.figure(figsize=(8,5))
best.head(8).plot(kind="barh")
plt.title("Best Selling Products")
plt.xlabel("Quantity Sold")
plt.tight_layout()
plt.savefig("static/best_sellers.png")
plt.close()


# -----------------------
# LOW SELLERS
# -----------------------
low = df.groupby("product")["quantity"].sum().sort_values()

plt.figure(figsize=(6,6))
low.head(5).plot(kind="pie", autopct="%1.1f%%")
plt.title("Low Selling Products")
plt.ylabel("")
plt.tight_layout()
plt.savefig("static/low_sellers.png")
plt.close()


# -----------------------
# DAILY SALES
# -----------------------
daily = df.groupby("date")["total"].sum()

plt.figure(figsize=(8,5))
daily.plot(marker="o")
plt.title("Daily Revenue Trend")
plt.ylabel("Revenue (₹)")
plt.tight_layout()
plt.savefig("static/daily_sales.png")
plt.close()


# -----------------------
# TOP CUSTOMERS
# -----------------------
customers = df.groupby("user_id")["total"].sum().sort_values(ascending=False)

plt.figure(figsize=(8,5))
customers.plot(kind="bar")
plt.title("Top Customers")
plt.ylabel("Amount Spent")
plt.tight_layout()
plt.savefig("static/top_customers.png")
plt.close()


# -----------------------
# CATEGORY SALES
# -----------------------
category_map = {
    "Tomato":"Vegetables",
    "Potato":"Vegetables",
    "Onion":"Vegetables",
    "Carrot":"Vegetables",
    "Spinach":"Vegetables",
    "Milk":"Dairy",
    "Curd":"Dairy",
    "Eggs":"Poultry",
    "Grapes":"Fruits"
}

df["category"] = df["product"].map(category_map)

cat = df.groupby("category")["total"].sum()

plt.figure(figsize=(6,6))
cat.plot(kind="pie", autopct="%1.1f%%")
plt.title("Category Wise Sales")
plt.ylabel("")
plt.tight_layout()
plt.savefig("static/category_sales.png")
plt.close()