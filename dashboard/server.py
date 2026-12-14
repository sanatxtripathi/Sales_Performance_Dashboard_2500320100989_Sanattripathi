import argparse
import csv
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "clean"


def read_dimension(filename, key):
    with (DATA_DIR / filename).open(encoding="utf-8-sig", newline="") as source:
        return {row[key]: row for row in csv.DictReader(source)}


def load_sales():
    dates = read_dimension("dim_date.csv", "date_key")
    products = read_dimension("dim_product.csv", "product_id")
    customers = read_dimension("dim_customer.csv", "customer_id")
    rows = []

    with (DATA_DIR / "fact_sales.csv").open(
        encoding="utf-8-sig", newline=""
    ) as source:
        for row in csv.DictReader(source):
            date = dates[row["date_key"]]
            product = products[row["product_id"]]
            customer = customers[row["customer_id"]]
            rows.append(
                {
                    "orderId": row["order_id"],
                    "date": date["full_date"],
                    "year": int(date["year_num"]),
                    "month": int(date["month_num"]),
                    "monthName": date["month_name"],
                    "region": customer["region"],
                    "state": customer["state"],
                    "customerId": customer["customer_id"],
                    "customerName": customer["customer_name"],
                    "productId": product["product_id"],
                    "productName": product["product_name"],
                    "category": product["category"],
                    "quantity": int(row["quantity"]),
                    "sales": float(row["sales_amount"]),
                    "discount": float(row["discount"]),
                    "paymentMethod": row["payment_method"],
                }
            )
    return rows


class DashboardHandler(BaseHTTPRequestHandler):
    sales = []

    def do_GET(self):
        if self.path == "/api/data":
            payload = json.dumps(self.sales, separators=(",", ":")).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
        elif self.path in ("/", "/index.html"):
            page = (Path(__file__).parent / "index.html").read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
        else:
            self.send_error(404, "Not found")

    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args))


def main():
    parser = argparse.ArgumentParser(description="Run the local sales dashboard.")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", "8000")))
    args = parser.parse_args()

    DashboardHandler.sales = load_sales()
    server = ThreadingHTTPServer(("0.0.0.0", args.port), DashboardHandler)
    print("Sales dashboard listening on port %s" % args.port)
    print("Loaded %s sales rows from %s" % (len(DashboardHandler.sales), DATA_DIR))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping dashboard.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
