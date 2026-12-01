class NotFound(Exception):
    pass


ALLOWED_STATUSES = {"open", "paid", "shipped", "cancelled"}


def get_order(db, tenant_id, order_id):
    order = db.orders.get(order_id)
    if order is None or order["tenant_id"] != tenant_id:
        raise NotFound(order_id)
    return order


def list_orders(db, tenant_id, page, page_size=20):
    rows = [o for o in db.orders.values() if o["tenant_id"] == tenant_id]
    rows.sort(key=lambda o: o["id"])
    start = page * page_size
    return rows[start:start + page_size]


def update_status(db, tenant_id, order_id, status):
    if status not in ALLOWED_STATUSES:
        raise ValueError(f"unknown status: {status}")
    order = db.orders.get(order_id)
    if order is None:
        raise NotFound(order_id)
    order["status"] = status
    return order
