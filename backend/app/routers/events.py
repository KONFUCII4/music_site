"""Роутер мероприятий: билеты, заказы (публичная покупка, админское управление)."""
from fastapi import APIRouter, Depends, HTTPException

from backend.app.auth import require_admin
from backend.app.database import get_connection
from backend.app.schemas import EventIn, TicketIn, OrderIn, OrderStatusIn

router = APIRouter(prefix="/api/events", tags=["Мероприятия"])


@router.get("")
def list_events():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM events ORDER BY event_date"
    ).fetchall()
    result = []
    for row in rows:
        event = dict(row)
        event["tickets"] = [
            dict(t) for t in conn.execute(
                "SELECT * FROM tickets WHERE event_id = ?", (row["id"],)
            ).fetchall()
        ]
        result.append(event)
    conn.close()
    return result


@router.get("/{event_id}")
def get_one(event_id: int):
    conn = get_connection()
    row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if row is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    event = dict(row)
    event["tickets"] = [
        dict(t) for t in conn.execute(
            "SELECT * FROM tickets WHERE event_id = ?", (event_id,)
        ).fetchall()
    ]
    conn.close()
    return event


@router.post("")
def create_event(data: EventIn, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO events (title, description, venue, event_date, poster_path) "
        "VALUES (?,?,?,?,?)",
        (data.title, data.description, data.venue, data.event_date, data.poster_path),
    )
    conn.commit()
    event_id = cur.lastrowid
    conn.close()
    return {"id": event_id, "status": "создано"}


@router.put("/{event_id}")
def edit_event(event_id: int, data: EventIn, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute(
        "UPDATE events SET title=?, description=?, venue=?, event_date=?, poster_path=? "
        "WHERE id=?",
        (data.title, data.description, data.venue, data.event_date,
         data.poster_path, event_id),
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    return {"status": "обновлено"}


@router.delete("/{event_id}")
def delete_event(event_id: int, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    return {"status": "удалено"}


@router.post("/{event_id}/tickets")
def add_ticket(event_id: int, data: TicketIn, admin=Depends(require_admin)):
    conn = get_connection()
    if conn.execute("SELECT id FROM events WHERE id = ?", (event_id,)).fetchone() is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Мероприятие не найдено")
    cur = conn.execute(
        "INSERT INTO tickets (event_id, type, price, quantity) VALUES (?,?,?,?)",
        (event_id, data.type, data.price, data.quantity),
    )
    conn.commit()
    ticket_id = cur.lastrowid
    conn.close()
    return {"id": ticket_id, "status": "создано"}


@router.delete("/tickets/{ticket_id}")
def remove_ticket(ticket_id: int, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute("DELETE FROM tickets WHERE id = ?", (ticket_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Тип билета не найден")
    return {"status": "удалено"}


@router.post("/{event_id}/tickets/{ticket_id}/order")
def create_order(event_id: int, ticket_id: int, data: OrderIn):
    """Публичный endpoint: оформление заказа билета."""
    conn = get_connection()
    ticket = conn.execute(
        "SELECT * FROM tickets WHERE id = ? AND event_id = ?", (ticket_id, event_id)
    ).fetchone()
    if ticket is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Тип билета не найден")
    if ticket["quantity"] < data.quantity:
        conn.close()
        raise HTTPException(status_code=400, detail="Недостаточно билетов в наличии")
    conn.execute(
        "UPDATE tickets SET quantity = quantity - ? WHERE id = ?",
        (data.quantity, ticket_id),
    )
    cur = conn.execute(
        "INSERT INTO orders (ticket_id, customer_name, customer_email, "
        "customer_phone, quantity, status) VALUES (?,?,?,?,?, 'ожидает')",
        (ticket_id, data.customer_name, data.customer_email,
         data.customer_phone, data.quantity),
    )
    conn.commit()
    order_id = cur.lastrowid
    conn.close()
    return {"id": order_id, "status": "заказ оформлен"}


@router.get("/admin/orders")
def list_orders(admin=Depends(require_admin)):
    conn = get_connection()
    rows = conn.execute(
        "SELECT orders.*, tickets.type AS ticket_type, tickets.price, "
        "events.title AS event_title FROM orders "
        "JOIN tickets ON tickets.id = orders.ticket_id "
        "JOIN events ON events.id = tickets.event_id "
        "ORDER BY orders.created_at DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.put("/admin/orders/{order_id}")
def set_order_status(order_id: int, data: OrderStatusIn, admin=Depends(require_admin)):
    conn = get_connection()
    cur = conn.execute(
        "UPDATE orders SET status = ? WHERE id = ?", (data.status, order_id)
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        raise HTTPException(status_code=404, detail="Заказ не найден")
    return {"status": "обновлено"}
