
from src.database import query
from src.rag import search_docs
from src.actions import refund_order, issue_certificate


def find_orders(email):
    return query("""
        SELECT o.id, c.title, o.amount, o.status
        FROM orders o
        JOIN customers u ON o.customer_id = u.id
        JOIN courses c ON o.course_id = c.id
        WHERE u.email = ?
    """, (email,))


def get_order(order_id, email):
    result = query("""
        SELECT o.id, c.title, o.amount, o.status,
               o.created_at, o.progress_pct,
               c.start_date
        FROM orders o
        JOIN courses c ON o.course_id = c.id
        JOIN customers u ON o.customer_id = u.id
        WHERE o.id = ? AND u.email = ?
    """, (order_id, email))

    if not result:
        return {"error": "Заказ не найден или недоступен"}

    return result[0]


def get_courses():
    return query("""
        SELECT id, title, price, start_date, status
        FROM courses
    """)


def tool(name, description, *params):
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": {
                    param: {"type": "string"}
                    for param in params
                },
                "required": list(params)
            }
        }
    }


TOOLS = [
    tool(
        "find_orders",
        "Find customer orders by email address",
        "email"
    ),
    tool(
        "get_order",
        "Get order details by order ID, including status, price and progress",
        "order_id"
    ),
    tool(
        "get_courses",
        "Get the list of available courses, prices, dates and statuses"
    ),
    tool(
        "search_docs",
        "Search documents for refund rules, certificate rules, "
        "course programs, teachers, workload and requirements",
        "query"
    )
]


FUNCTIONS = {
    "find_orders": find_orders,
    "get_order": get_order,
    "get_courses": get_courses,
    "search_docs": search_docs
}

TOOLS.extend([
    tool(
        "refund_order",
        "Refund a paid order if refund rules are satisfied",
        "order_id",
        "reason"
    ),
    tool(
        "issue_certificate",
        "Issue a certificate if course completion requirements are satisfied",
        "order_id"
    )
])

FUNCTIONS.update({
    "refund_order": refund_order,
    "issue_certificate": issue_certificate
})