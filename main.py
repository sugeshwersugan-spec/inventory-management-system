# Inventory Management System
# Add/remove products, check stock and get low stock alerts.
# Everything is saved in SQLite, so nothing is lost when you close it.

import sqlite3

LOW_STOCK = 5  # warn when stock is this or less

db = sqlite3.connect("inventory.db")
db.execute("""
    CREATE TABLE IF NOT EXISTS products (
        name TEXT PRIMARY KEY COLLATE NOCASE,
        quantity INTEGER NOT NULL
    )
""")


def ask_number(message):
    # Keep asking until we get a proper number
    while True:
        value = input(message).strip()
        if value.isdecimal():
            return int(value)
        print("Please enter a whole number (0 or more).")


def add_product():
    name = input("Product name: ").strip()
    if not name:
        print("Name can't be empty.")
        return

    qty = ask_number("Quantity to add: ")

    # If the product already exists, just increase its stock
    db.execute(
        "INSERT INTO products VALUES (?, ?) "
        "ON CONFLICT(name) DO UPDATE SET quantity = quantity + excluded.quantity",
        (name, qty),
    )
    db.commit()
    print(f"Added {qty} of {name}.")


def remove_product():
    name = input("Product to remove: ").strip()
    result = db.execute("DELETE FROM products WHERE name = ?", (name,))
    db.commit()

    if result.rowcount:
        print(f"{name} removed.")
    else:
        print("That product isn't in the list.")


def sell_stock():
    name = input("Product sold: ").strip()
    row = db.execute("SELECT quantity FROM products WHERE name = ?", (name,)).fetchone()

    if row is None:
        print("That product isn't in the list.")
        return

    qty = ask_number("Quantity sold: ")
    if qty > row[0]:
        print(f"Not enough stock. Only {row[0]} left.")
        return

    db.execute("UPDATE products SET quantity = quantity - ? WHERE name = ?", (qty, name))
    db.commit()
    print(f"Done. {row[0] - qty} left.")

    if row[0] - qty <= LOW_STOCK:
        print(f"Heads up: {name} is running low!")


def view_stock():
    rows = db.execute("SELECT name, quantity FROM products ORDER BY name").fetchall()
    if not rows:
        print("No products yet.")
        return

    print(f"\n{'Product':<20}Stock")
    print("-" * 26)
    for name, qty in rows:
        print(f"{name:<20}{qty}")


def low_stock_alert():
    rows = db.execute(
        "SELECT name, quantity FROM products WHERE quantity <= ?", (LOW_STOCK,)
    ).fetchall()

    if not rows:
        print("All good, nothing is running low.")
        return

    print("Time to restock:")
    for name, qty in rows:
        print(f"  {name} - only {qty} left")


def main():
    actions = {
        "1": add_product,
        "2": remove_product,
        "3": sell_stock,
        "4": view_stock,
        "5": low_stock_alert,
    }

    while True:
        print("\n1. Add product / stock")
        print("2. Remove product")
        print("3. Sell stock")
        print("4. View stock")
        print("5. Low stock alerts")
        print("6. Exit")

        choice = input("Choose (1-6): ").strip()

        if choice == "6":
            print("Bye!")
            break
        elif choice in actions:
            actions[choice]()
        else:
            print("Invalid choice, try again.")


if __name__ == "__main__":
    main()
    db.close()
