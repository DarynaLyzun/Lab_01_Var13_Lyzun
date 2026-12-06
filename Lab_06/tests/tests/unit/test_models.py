"""Unit-тести доменних моделей Device, Computer, Printer, Manufacturer."""

import pytest

from inventory_service.models import Computer, Manufacturer, Printer


def test_manufacturer_str() -> None:
    m = Manufacturer("Lenovo", "China")
    assert str(m) == "Lenovo (China)"


def test_create_computer_properties(dell: Manufacturer) -> None:
    pc = Computer(" INV-1 ", dell, " XPS 15 ", 65000.555, cpu="i7", ram_gb=32)
    assert pc.inventory_number == "INV-1"
    assert pc.manufacturer == dell
    assert pc.model == "XPS 15"
    assert pc.cost == pytest.approx(65000.56)
    assert pc.device_category() == "Computer"
    assert "XPS 15" in str(pc)
    assert "Computer(" in repr(pc)


def test_create_printer_properties(hp: Manufacturer) -> None:
    pr = Printer("INV-2", hp, "LaserJet", 12000.0, is_color=True)
    assert pr.device_category() == "Printer"
    assert pr.is_color is True


def test_device_equality(dell: Manufacturer, hp: Manufacturer) -> None:
    d1 = Computer("INV-1", dell, "Model A", 10000.0)
    d2 = Printer("INV-1", hp, "Model B", 5000.0)
    d3 = Computer("INV-2", dell, "Model A", 10000.0)
    assert d1 == d2
    assert d1 != d3
    assert (d1 == "INV-1") is False


@pytest.mark.parametrize("bad_cost", [-0.01, -100.0, -9999.5])
def test_invalid_cost_raises(dell: Manufacturer, bad_cost: float) -> None:
    with pytest.raises(ValueError):
        Computer("INV-BAD", dell, "Model", bad_cost)


def test_boundary_zero_cost(dell: Manufacturer) -> None:
    pc = Computer("INV-ZERO", dell, "Donated PC", 0.0)
    assert pc.cost == 0.0
