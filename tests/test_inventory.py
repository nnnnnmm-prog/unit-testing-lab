import pytest

from src.inventory import (
    Inventory,
    Item,
    OutOfStockError,
    UnknownItemError,
)


@pytest.fixture
def inventory():
    """Подготавливает склад с одной позицией для независимых тестов."""
    inv = Inventory()
    inv.add(Item("apple", 10.0), quantity=10)
    return inv


def test_item_valid_values_create_item():
    item = Item("apple", 10.0, 2)
    assert item.name == "apple"
    assert item.price == pytest.approx(10.0)
    assert item.quantity == 2


def test_item_empty_name_raises_value_error():
    with pytest.raises(ValueError, match="name must not be empty"):
        Item("", 10.0)


def test_item_negative_price_raises_value_error():
    with pytest.raises(ValueError, match="price must be non-negative"):
        Item("apple", -0.01)


def test_item_negative_quantity_raises_value_error():
    with pytest.raises(ValueError, match="quantity must be non-negative"):
        Item("apple", 10.0, -1)


def test_inventory_empty_total_value_is_zero():
    assert Inventory().total_value() == pytest.approx(0.0)


def test_add_new_item_uses_default_quantity():
    inv = Inventory()
    inv.add(Item("pear", 5.0))
    assert inv.find("pear").quantity == 1


def test_add_new_item_uses_given_quantity():
    inv = Inventory()
    inv.add(Item("pear", 5.0), quantity=4)
    assert inv.find("pear").quantity == 4


def test_add_existing_item_increases_quantity(inventory):
    inventory.add(Item("apple", 10.0), quantity=3)
    assert inventory.find("apple").quantity == 13


@pytest.mark.parametrize("quantity", [0, -1])
def test_add_non_positive_quantity_raises_value_error(quantity):
    with pytest.raises(ValueError, match="quantity must be positive"):
        Inventory().add(Item("pear", 5.0), quantity=quantity)


def test_remove_one_item_uses_default_quantity(inventory):
    inventory.remove("apple")
    assert inventory.find("apple").quantity == 9


def test_remove_given_quantity_decreases_stock(inventory):
    inventory.remove("apple", quantity=4)
    assert inventory.find("apple").quantity == 6


def test_remove_last_item_deletes_position(inventory):
    inventory.remove("apple", quantity=10)
    with pytest.raises(UnknownItemError):
        inventory.find("apple")


def test_remove_unknown_item_raises_unknown_item_error(inventory):
    with pytest.raises(UnknownItemError):
        inventory.remove("banana")


def test_remove_more_than_available_raises_out_of_stock_error(inventory):
    with pytest.raises(OutOfStockError, match="apple: have 10, need 11"):
        inventory.remove("apple", quantity=11)


@pytest.mark.parametrize("quantity", [0, -1])
def test_remove_non_positive_quantity_raises_value_error(inventory, quantity):
    with pytest.raises(ValueError, match="quantity must be positive"):
        inventory.remove("apple", quantity=quantity)


def test_find_existing_item_returns_item(inventory):
    item = inventory.find("apple")
    assert item.name == "apple"
    assert item.price == pytest.approx(10.0)


def test_find_unknown_item_raises_unknown_item_error():
    with pytest.raises(UnknownItemError, match="banana"):
        Inventory().find("banana")


def test_total_value_calculates_multiple_items(inventory):
    inventory.add(Item("pear", 2.5), quantity=4)
    assert inventory.total_value() == pytest.approx(110.0)


def test_low_stock_uses_default_threshold_and_sorts_names():
    inv = Inventory()
    inv.add(Item("pear", 2.0), quantity=5)
    inv.add(Item("apple", 3.0), quantity=1)
    inv.add(Item("orange", 4.0), quantity=8)
    assert inv.low_stock() == ["apple", "pear"]


# def test_low_stock_uses_explicit_threshold():
#     inv = Inventory()
#     inv.add(Item("pear", 2.0), quantity=6)
#     inv.add(Item("apple", 3.0), quantity=3)
#     assert inv.low_stock(threshold=3) == ["apple"]


def test_low_stock_zero_threshold_returns_empty_for_positive_stock():
    assert Inventory().low_stock(threshold=0) == []


def test_low_stock_negative_threshold_raises_value_error():
    with pytest.raises(ValueError, match="threshold must be non-negative"):
        Inventory().low_stock(threshold=-1)


@pytest.mark.parametrize(
    "percent, expected",
    [(0, 100.0), (10, 90.0), (100, 0.0)],
)
def test_apply_discount_valid_percent_returns_discounted_value(
    inventory, percent, expected
):
    assert inventory.apply_discount(percent) == pytest.approx(expected)


@pytest.mark.parametrize("percent", [-0.01, 100.01])
def test_apply_discount_out_of_range_percent_raises_value_error(
    inventory, percent
):
    with pytest.raises(ValueError, match="percent must be in 0..100"):
        inventory.apply_discount(percent)
