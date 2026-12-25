import sqlite3

from src.database import DB_PATH

TODAY = "2026-12-15"
REFUND_DATE = "2026-12-01"


def refund_order(order_id, email, reason):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("BEGIN IMMEDIATE")

        order = conn.execute("""
            SELECT o.*, c.start_date
            FROM orders o
            JOIN customers u ON o.customer_id = u.id
            JOIN courses c ON o.course_id = c.id
            WHERE o.id = ? AND u.email = ?
        """, (order_id, email)).fetchone()

        if not order:
            return {"error": "Заказ не найден или недоступен"}

        if order["status"] == "refunded":
            return {"error": "Возврат уже оформлен"}

        if order["status"] != "paid":
            return {"error": "Заказ не оплачен"}

        allowed = (
            order["start_date"] > TODAY
            or (
                order["created_at"] >= REFUND_DATE
                and order["progress_pct"] < 30
            )
        )

        if not allowed:
            return {"error": "Условия возврата не выполнены"}

        conn.execute("""
            INSERT INTO refunds
                (order_id, amount, created_at, reason)
            VALUES (?, ?, ?, ?)
        """, (order_id, order["amount"], TODAY, reason))

        conn.execute("""
            UPDATE orders
            SET status = 'refunded'
            WHERE id = ?
        """, (order_id,))

        return {
            "status": "success",
            "order_id": order_id,
            "amount": order["amount"],
            "message": "Возврат оформлен. Деньги поступят за 5–10 рабочих дней."
        }


def issue_certificate(order_id, email):
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("BEGIN IMMEDIATE")

        order = conn.execute("""
            SELECT o.*
            FROM orders o
            JOIN customers u ON o.customer_id = u.id
            WHERE o.id = ? AND u.email = ?
        """, (order_id, email)).fetchone()

        if not order:
            return {"error": "Заказ не найден или недоступен"}

        certificate = conn.execute("""
            SELECT created_at
            FROM certificates
            WHERE order_id = ?
        """, (order_id,)).fetchone()

        if certificate:
            return {
                "status": "already_issued",
                "order_id": order_id,
                "created_at": certificate["created_at"],
                "message": "Сертификат уже выдан"
            }

        if order["status"] != "paid":
            return {"error": "Заказ не оплачен"}

        if order["progress_pct"] < 80:
            return {
                "error": "Для получения сертификата необходимо пройти не менее 80% курса",
                "progress_pct": order["progress_pct"]
            }

        conn.execute("""
            INSERT INTO certificates (order_id, created_at)
            VALUES (?, ?)
        """, (order_id, TODAY))

        return {
            "status": "success",
            "order_id": order_id,
            "created_at": TODAY,
            "message": "Сертификат успешно выдан"
        }