import json
import os
from datetime import datetime


class StoreSystem:
    def __init__(self, filename="store_data.json", vat_rate=0.15):
        self.filename = filename
        self.vat_rate = vat_rate
        self.data = self.load_data()

    def load_data(self):
        if os.path.exists(self.filename):
            with open(self.filename, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"products": {}, "invoices": []}

    def save_data(self):
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=4)

    def add_product(self, sku: str, name: str, price: float, quantity: int):
        if price < 0 or quantity < 0:
            raise ValueError("السعر والكمية يجب أن يكونا صفر أو أكبر.")
        if sku in self.data["products"]:
            self.data["products"][sku]["quantity"] += quantity
        else:
            self.data["products"][sku] = {
                "name": name,
                "price": float(price),
                "quantity": int(quantity),
            }
        self.save_data()

    def create_invoice(self, items: list[tuple[str, int]]):
        """items: قائمة من (sku, qty)"""
        invoice_lines = []
        subtotal = 0.0

        for sku, qty in items:
            product = self.data["products"].get(sku)
            if not product:
                raise ValueError(f"المنتج برمز {sku} غير موجود.")
            if qty <= 0 or product["quantity"] < qty:
                raise ValueError(f"الكمية المطلوبة غير متوفرة للمنتج: {product['name']}")

        for sku, qty in items:
            product = self.data["products"][sku]
            product["quantity"] -= qty
            line_total = round(product["price"] * qty, 2)
            subtotal += line_total
            invoice_lines.append({
                "sku": sku,
                "name": product["name"],
                "qty": qty,
                "unit_price": product["price"],
                "line_total": line_total,
            })

        subtotal = round(subtotal, 2)
        vat_amount = round(subtotal * self.vat_rate, 2)
        total = round(subtotal + vat_amount, 2)

        invoice = {
            "invoice_id": f"INV-{len(self.data['invoices']) + 1:04d}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "lines": invoice_lines,
            "subtotal": subtotal,
            "vat": vat_amount,
            "total": total,
        }

        self.data["invoices"].append(invoice)
        self.save_data()
        return invoice

    def sales_summary(self):
        total_invoices = len(self.data["invoices"])
        total_revenue = round(sum(inv["total"] for inv in self.data["invoices"]), 2)
        total_vat = round(sum(inv["vat"] for inv in self.data["invoices"]), 2)
        low_stock = [
            {"sku": sku, **p}
            for sku, p in self.data["products"].items()
            if p["quantity"] <= 5
        ]
        return {
            "total_invoices": total_invoices,
            "total_revenue": total_revenue,
            "total_vat": total_vat,
            "low_stock_products": low_stock,
        }


if __name__ == "__main__":
    app = StoreSystem()
    app.add_product("P001", "قهوة مختصة 250g", 45.0, 20)
    app.add_product("P002", "كوب زجاجي", 18.0, 4)

    inv = app.create_invoice([("P001", 2), ("P002", 1)])
    print("تم إصدار الفاتورة:", inv["invoice_id"], "| الإجمالي:", inv["total"])
    print("ملخص المبيعات:", app.sales_summary())
