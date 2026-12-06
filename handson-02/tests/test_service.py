from app.models import OrderItem, OrderRequest
from app.repository import OrderRepository
from app.service import OrderService


def test_create_order_calculates_total_and_saves_order() -> None:
    service = OrderService(OrderRepository())
    request = OrderRequest(
        customer_name="Anu",
        items=[
            OrderItem(name="Notebook", quantity=2, unit_price=50),
            OrderItem(name="Pen", quantity=1, unit_price=20),
        ],
    )

    order = service.create_order(request)

    assert order.order_id == 1
    assert order.customer_name == "Anu"
    assert order.total == 120.0
    assert service.list_orders() == [order]


def test_order_ids_increase_for_each_saved_order() -> None:
    service = OrderService(OrderRepository())
    request = OrderRequest(
        customer_name="Anu",
        items=[OrderItem(name="Pen", quantity=1, unit_price=20)],
    )

    first_order = service.create_order(request)
    second_order = service.create_order(request)

    assert first_order.order_id == 1
    assert second_order.order_id == 2
    assert [order.order_id for order in service.list_orders()] == [1, 2]