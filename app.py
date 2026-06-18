from flask import Flask, render_template, request, session, redirect
import pandas as pd
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "farmfresh_secret_key"

# -----------------------------
# LOAD PRODUCTS
# -----------------------------
PRODUCTS_FILE = "products.csv"

def load_products():
    return pd.read_csv(PRODUCTS_FILE)


# -----------------------------
# LOGIN PAGE
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        user_id = request.form.get("user_id", "").strip()
        password = request.form.get("password", "").strip()

        try:
            users = pd.read_csv("users.csv")

            user = users[
                (users["user_id"].astype(str) == user_id) &
                (users["password"].astype(str) == password)
            ]

            if not user.empty:

                role = user.iloc[0]["role"]

                session.clear()
                session["user"] = user_id
                session["role"] = role

                if role == "owner":
                    return redirect("/owner")

                return redirect("/customer")

            return render_template(
                "login.html",
                error="Invalid User ID or Password"
            )

        except Exception as e:
            return f"Error: {e}"

    return render_template("login.html")
# -----------------------------
# CUSTOMER PAGE (PRODUCT LIST)
# -----------------------------
@app.route("/customer")
def customer():
    if session.get("role") != "customer":
        return redirect("/")

    products = load_products()

    return render_template(
        "customer.html",
        products=products.to_dict(orient="records"),
        cart=session.get("cart", [])
    )


# -----------------------------
# ADD TO CART (QUANTITY FIXED)
# -----------------------------
@app.route("/add_to_cart", methods=["POST"])
def add_to_cart():
    if session.get("role") != "customer":
        return redirect("/")

    product = request.form["product"]
    price = int(request.form["price"])

    cart = session.get("cart", [])

    found = False

    for item in cart:
        if item["product"] == product:
            item["quantity"] += 1
            found = True
            break

    if not found:
        cart.append({
            "product": product,
            "price": price,
            "quantity": 1
        })

    session["cart"] = cart

    return redirect("/customer")


# -----------------------------
# VIEW CART
# -----------------------------
@app.route("/cart")
def cart():
    if session.get("role") != "customer":
        return redirect("/")

    cart = session.get("cart", [])

    total = 0
    for item in cart:
        total += item["price"] * item["quantity"]

    return render_template("cart.html", cart=cart, total=total)


# -----------------------------
# PLACE ORDER (SAVE TO CSV)
# -----------------------------
@app.route("/place_order")
def place_order():
    if session.get("role") != "customer":
        return redirect("/")

    cart = session.get("cart", [])

    if len(cart) == 0:
        return "Cart is empty ❌"

    file_exists = os.path.isfile("orders.csv")

    order_rows = []

    for item in cart:
         order_rows.append({
            "order_id": int(datetime.now().timestamp()),
            "user_id": session.get("user"),
            "product": item["product"],
            "quantity": item["quantity"],
            "price": item["price"],
            "total": item["price"] * item["quantity"],
            "date": str(datetime.now().date())
        })
    df = pd.DataFrame(order_rows)

    if file_exists:
        df.to_csv("orders.csv", mode="a", header=False, index=False)
    else:
        df.to_csv("orders.csv", index=False)

    session["cart"] = []

    return render_template("success.html")


# -----------------------------
# OWNER DASHBOARD (ANALYTICS)
# -----------------------------
@app.route("/owner")
def owner():

    if session.get("role") != "owner":
        return redirect("/")

    if not os.path.exists("orders.csv"):
        return render_template(
            "owner_dashboard.html",
            total_sales=0,
            total_orders=0,
            total_customers=0,
            best_product="No Data"
        )

    try:
        df = pd.read_csv("orders.csv")

        # Fix old CSV formats
        if "quantity" not in df.columns:
            df["quantity"] = 1

        if "total" not in df.columns:
            df["total"] = df["price"] * df["quantity"]

        # Generate Charts
        import analysis

        # KPI Metrics
        total_sales = int(df["total"].sum())

        total_orders = len(df)

        total_customers = df["user_id"].nunique()

        best_product = (
            df.groupby("product")["quantity"]
            .sum()
            .idxmax()
        )

        return render_template(
            "owner_dashboard.html",
            total_sales=total_sales,
            total_orders=total_orders,
            total_customers=total_customers,
            best_product=best_product
        )

    except Exception as e:
        return f"Dashboard Error: {e}"
# -----------------------------
# LOGOUT
# -----------------------------


@app.route("/logout")
def logout():
    session.clear()
    return render_template("logout.html")

# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)