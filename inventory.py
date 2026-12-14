
"""
inventory.py: Hanterar produkter och CSV-databasen.

__author__  = "Förnamn Efternamn"
__version__ = "1.0.0"
__email__   = "förnamn.efternamn@elev.ga.ntig.se"
"""

import csv
import uuid
import os


# Databasens filnamn
DATABASE_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "inventory.csv"
)

# Kolumner i CSV-filen
FIELDNAMES = ["id", "name", "description", "price", "quantity"]


def load_inventory():
    """Laddar alla produkter från CSV-filen."""

    products = []

    try:
        if not os.path.exists(DATABASE_FILE):
            return products

        with open(DATABASE_FILE, "r", encoding="utf-8-sig",
                  newline="") as file:

            reader = csv.DictReader(file)

            for row in reader:
                try:
                    product = {
                        "id": row["id"],
                        "name": row["name"],
                        "description": row["description"],
                        "price": float(row["price"]),
                        "quantity": int(row["quantity"])
                    }

                    if product["price"] < 0 or product["quantity"] < 0:
                        continue

                    products.append(product)

                except (ValueError, KeyError, TypeError):
                    continue

    except (OSError, csv.Error):
        raise RuntimeError("Kunde inte läsa databasfilen.")

    return products


def save_inventory(products):
    """Sparar alla produkter i CSV-filen."""

    try:
        with open(DATABASE_FILE, "w", encoding="utf-8",
                  newline="") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=FIELDNAMES
            )

            writer.writeheader()
            writer.writerows(products)

        return True

    except (OSError, csv.Error):
        return False


def add_product(products, name, description, price, quantity):
    """Skapar en ny produkt och lägger till den i lagret."""

    product = {
        "id": str(uuid.uuid4()),
        "name": name,
        "description": description,
        "price": price,
        "quantity": quantity
    }

    products.append(product)

    return product


def edit_product(product, name, description, price, quantity):
    """Uppdaterar informationen om en produkt."""

    product["name"] = name
    product["description"] = description
    product["price"] = price
    product["quantity"] = quantity


def delete_product(products, product):
    """Tar bort en produkt från lagret."""

    if product in products:
        products.remove(product)


def get_statistics(products):
    """Räknar ut statistik om lagret."""

    if not products:
        return None

    total_quantity = sum(p["quantity"] for p in products)

    total_value = sum(
        p["price"] * p["quantity"] for p in products
    )

    most_expensive = max(
        products, key=lambda p: p["price"]
    )

    most_stocked = max(
        products, key=lambda p: p["quantity"]
    )

    return {
        "product_count": len(products),
        "total_quantity": total_quantity,
        "total_value": total_value,
        "most_expensive": most_expensive,
        "most_stocked": most_stocked
    }