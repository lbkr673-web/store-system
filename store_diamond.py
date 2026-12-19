import hashlib, secrets, json

class DiamondStore:
    def __init__(self):
        self.products = {}
        self.invoices = []
        self.log = []
        self.salt = secrets.token_hex(8)
        self.admin_hash = self.fingerprint("fake-admin-password")
        self.fails = 0

    def fingerprint(self, text):
        return hashlib.sha256((self.salt + text).encode()).hexdigest()

    def login(self, password):
        if self.fails >= 3:
            self.log.append("LOCKED")
            return "locked"
        if self.fingerprint(password) == self.admin_hash:
            self.fails = 0
            self.log.append("LOGIN OK")
            return "welcome QITAR VIP"
        self.fails += 1
        self.log.append("LOGIN FAIL")
        return "wrong password " + str(self.fails)

    def add(self, sku, name, price, qty):
        self.products[sku] = {"name": name, "price": price, "qty": qty}

    def search(self, word):
        return [p for p in self.products.values() if word in p["name"]]

    def invoice(self, sku, qty):
        p = self.products[sku]
        if p["qty"] < qty:
            return "not enough stock"
        p["qty"] -= qty
        subtotal = round(p["price"] * qty, 2)
        vat = round(subtotal * 0.15, 2)
        total = round(subtotal + vat, 2)
        inv = {"id": "INV-" + str(len(self.invoices) + 1).zfill(4),
               "item": p["name"], "qty": qty, "total": total}
        inv["fingerprint"] = hashlib.sha256(
            json.dumps(inv, ensure_ascii=False).encode()).hexdigest()[:16]
        self.invoices.append(inv)
        self.log.append("INVOICE " + inv["id"])
        return inv

    def summary(self):
        revenue = round(sum(i["total"] for i in self.invoices), 2)
        low = [p["name"] for p in self.products.values() if p["qty"] <= 5]
        return {"revenue": revenue, "invoices": len(self.invoices), "low_stock": low}

store = DiamondStore()
print(store.login("wrong"))
print(store.login("fake-admin-password"))
store.add("P001", "coffee", 45, 20)
store.add("P002", "glass cup", 18, 4)
print(store.search("coffee"))
print(store.invoice("P001", 2))
print(store.summary())
print(store.log)
