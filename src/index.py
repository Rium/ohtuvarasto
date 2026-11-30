import math
from threading import Lock

from flask import Flask, abort, redirect, render_template, request, url_for

from varasto import Varasto

app = Flask(__name__)
warehouses = {}
warehouse_creation_lock = Lock()
stock_update_lock = Lock()


def _number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        volume = _number(request.form.get("volume"))
        if not name or volume is None or volume <= 0:
            return render_template(
                "index.html",
                warehouses=warehouses,
                error="Enter a name and a positive, valid volume.",
            ), 400

        with warehouse_creation_lock:
            warehouse_id = max(warehouses, default=0) + 1
            warehouses[warehouse_id] = {"name": name, "stock": Varasto(volume)}
        return redirect(url_for("index"))

    return render_template("index.html", warehouses=warehouses)


def _update_stock(warehouse_id, adding):
    warehouse = warehouses.get(warehouse_id)
    if warehouse is None:
        abort(404)

    amount = _number(request.form.get("amount"))
    if amount is None or amount < 0:
        return render_template(
            "index.html",
            warehouses=warehouses,
            error="Enter a valid non-negative amount.",
        ), 400

    with stock_update_lock:
        if adding:
            warehouse["stock"].lisaa_varastoon(amount)
        else:
            warehouse["stock"].ota_varastosta(amount)
    return redirect(url_for("index"))


@app.post("/warehouses/<int:warehouse_id>/add")
def add_stock(warehouse_id):
    return _update_stock(warehouse_id, adding=True)


@app.post("/warehouses/<int:warehouse_id>/remove")
def remove_stock(warehouse_id):
    return _update_stock(warehouse_id, adding=False)


if __name__ == "__main__":
    app.run()
