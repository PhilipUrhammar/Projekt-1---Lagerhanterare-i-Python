
"""
main.py: Lagedit 1.0 - Lagerhanteringsprogram

__author__  = "Philip urhammar"
__version__ = "1.0.0"
__email__   = "philip.urhammar@elev.ga.dbgy.se"
"""

import curses
import inventory
import os
os.system("cls" if os.name == "nt" else "clear")

def format_price(price):
    formatted = f"{price:,.2f}"
    formatted = formatted.replace(",", " ")
    formatted = formatted.replace(".", ",")
    return formatted + " kr"

def format_cell(text, width):
    text = str(text)
    max_length = width - 2
    if len(text) > max_length:
        text = text[:max_length - 2] + ".."
    return text.ljust(width)

def setup_colors():
    curses.start_color()
    curses.use_default_colors()

    curses.init_pair(1, curses.COLOR_WHITE, -1)
    curses.init_pair(2, curses.COLOR_WHITE, curses.COLOR_BLUE)
    curses.init_pair(3, curses.COLOR_CYAN, -1)
    curses.init_pair(4, curses.COLOR_RED, -1)
    curses.init_pair(5, curses.COLOR_GREEN, -1)


def add_text(window, y, x, text, color=0):
    height, width = window.getmaxyx()

    if 0 <= y < height and 0 <= x < width:
        text = str(text)[:width - x - 1]

        try:
            window.addstr(y, x, text, color)
        except curses.error:
            pass


def draw_header(window, title):
    height, width = window.getmaxyx()

    add_text(window, 0, 1, title, curses.color_pair(3))

    instructions = (
        "[UPP]/[NER] Navigera   [ENTER] Välj   "
        "[N] Ny produkt   [S] Spara   [ESC] Avsluta"
    )

    if width > 100:
        add_text(
            window, 0, width - len(instructions) - 5,
            instructions, curses.color_pair(1)
        )
    else:
        add_text(window, 1, 1, instructions, curses.color_pair(1))

    add_text(window, 2, 0, "_" * (width - 1))

def truncate(text, max_length):
    text = str(text)
    if len(text) > max_length:
        return text[max_length - 2:] + ".."
    return text

def draw_inventory(window, products, selected):
    window.clear()

    height, width = window.getmaxyx()

    draw_header(window, "Lagedit 1.0")

    name_width = min(28, max(12, width // 5))
    price_width = 14
    quantity_width = 10
    number_width = 5

    description_width = max(
        10,
        width - name_width - price_width - quantity_width
        - number_width - 12
    )

    name_x = 7
    description_x = name_x + name_width + 2
    price_x = description_x + description_width + 2
    quantity_x = price_x + price_width + 2

    add_text(window, 4, 1, "▢", curses.color_pair(3))
    add_text(window, 4, name_x, "NAMN", curses.color_pair(3))
    add_text(window, 4, description_x,
        "BESKRIVNING", curses.color_pair(3)
    )
    add_text(window, 4, price_x, "PRIS", curses.color_pair(3))
    add_text(
        window, 4, quantity_x,
        "KVANTITET", curses.color_pair(3)
    )

    add_text(window, 5, 0, "_" * (width - 1))

    visible_rows = max(1, height - 8)

    start = 0
    if selected >= visible_rows:
        start = selected - visible_rows + 1

    for index in range(
        start,
        min(len(products), start + visible_rows)
    ):
        product = products[index]
        y = 6 + index - start

        color = (
            curses.color_pair(2)
            if index == selected
            else curses.color_pair(1)
        )

        add_text(window, y, 0, " " * (width - 1), color)

        add_text(window, y, 1, index + 1, color)

        add_text(
            window, y, name_x,
            format_cell(product["name"], name_width), color
        )
        add_text(
            window, y, description_x,
            format_cell(product["description"], description_width), color
        )
        add_text(
            window, y, price_x,
            format_cell(format_price(product["price"]), price_width), color
        )
        add_text(
            window, y, quantity_x,
            format_cell(product["quantity"], quantity_width), color
        )


    add_text(
        window, height - 1, 1,
        f"Antal produkter: {len(products)}",
        curses.color_pair(3)
    )

    window.refresh()


def get_input(window, prompt, default=""):
    height, width = window.getmaxyx()

    window.clear()
    add_text(window, 1, 1, prompt, curses.color_pair(3))

    if default:
        add_text(window, 2, 1, f"Nuvarande värde: {default}")

    add_text(window, 4, 1, "> ")
    window.refresh()

    curses.echo()
    curses.curs_set(1)

    try:
        value = window.getstr(
            4, 3, max(1, min(200, width - 5))
        ).decode("utf-8").strip()

    except (curses.error, UnicodeDecodeError):
        value = None

    finally:
        curses.noecho()
        curses.curs_set(0)

    if value == "" and default:
        return default

    return value


def show_message(window, message, color=5):
    window.clear()

    add_text(
        window, 2, 2,
        message, curses.color_pair(color)
    )

    add_text(window, 4, 2, "Tryck på valfri tangent för att fortsätta.")

    window.refresh()
    window.getch()


def show_details(window, product):
    while True:
        window.clear()
        draw_header(window, "PRODUKTDETALJER")

        add_text(window, 4, 2, f"ID: {product['id']}")
        add_text(window, 6, 2, f"Namn: {product['name']}")
        add_text(
            window, 7, 2,
            f"Beskrivning: {product['description']}"
        )
        add_text(
            window, 8, 2,
            f"Pris: {format_price(product['price'])}"
        )
        add_text(
            window, 9, 2,
            f"Kvantitet: {product['quantity']}"
        )

        add_text(
            window, 12, 2,
            "HANTERA PRODUKT", curses.color_pair(3)
        )
        add_text(window, 14, 2, "[MELLANSLAG] Redigera produkt")
        add_text(window, 15, 2, "[DEL] Ta bort produkt")
        add_text(window, 16, 2, "[ESC] Gå tillbaka")

        window.refresh()

        key = window.getch()

        if key == 27:
            return False

        elif key == ord(" "):
            edit_product(window, product)

        elif key in (curses.KEY_DC, 127, 330):
            if delete_product(window, product):
                return True


def add_product(window, products):
    name = get_input(window, "Ange produktens namn:")

    if name is None:
        return

    if not name:
        show_message(window, "Namnet får inte vara tomt.", 4)
        return

    description = get_input(
        window, "Ange produktens beskrivning:"
    )

    if description is None:
        return

    price = get_input(window, "Ange produktens pris:")

    if price is None:
        return

    try:
        price = float(price.replace(",", "."))

        if price < 0:
            raise ValueError

    except ValueError:
        show_message(window, "Ange ett giltigt pris.", 4)
        return

    quantity = get_input(window, "Ange produktens kvantitet:")

    if quantity is None:
        return

    try:
        quantity = int(quantity)

        if quantity < 0:
            raise ValueError

    except ValueError:
        show_message(window, "Ange en giltig kvantitet.", 4)
        return

    product = inventory.add_product(
        products, name, description, price, quantity
    )

    if inventory.save_inventory(products):
        show_message(window, "Produkten har lagts till!")
    else:
        inventory.delete_product(products, product)
        show_message(window, "Kunde inte spara produkten.", 4)


def edit_product(window, product):
    name = get_input(
        window, "Ändra namn:", product["name"]
    )

    if name is None:
        return

    description = get_input(
        window, "Ändra beskrivning:",
        product["description"]
    )

    if description is None:
        return

    price = get_input(
        window, "Ändra pris:", str(product["price"])
    )

    if price is None:
        return

    try:
        price = float(price.replace(",", "."))

        if price < 0:
            raise ValueError

    except ValueError:
        show_message(window, "Ogiltigt pris.", 4)
        return

    quantity = get_input(
        window, "Ändra kvantitet:",
        str(product["quantity"])
    )

    if quantity is None:
        return

    try:
        quantity = int(quantity)

        if quantity < 0:
            raise ValueError

    except ValueError:
        show_message(window, "Ogiltig kvantitet.", 4)
        return

    old_product = product.copy()

    inventory.edit_product(
        product, name, description, price, quantity
    )

    if inventory.save_inventory(
        inventory.load_inventory()
    ):
        show_message(window, "Produkten har ändrats.")
    else:
        product.update(old_product)
        show_message(window, "Kunde inte spara ändringarna.", 4)


def delete_product(window, product):
    answer = get_input(
        window,
        f"Vill du ta bort {product['name']}? (J/N):"
    )

    if answer is None:
        return False

    if answer.lower() != "j":
        show_message(window, "Borttagningen avbröts.")
        return False

    return True


def show_statistics(window, products):
    stats = inventory.get_statistics(products)

    window.clear()
    draw_header(window, "LAGERSTATISTIK")

    if stats is None:
        add_text(window, 5, 2, "Lagret är tomt.")
    else:
        add_text(
            window, 5, 2,
            f"Olika produkter: {stats['product_count']}"
        )
        add_text(
            window, 6, 2,
            f"Totalt antal: {stats['total_quantity']}"
        )
        add_text(
            window, 7, 2,
            f"Lagervärde: {format_price(stats['total_value'])}"
        )
        add_text(
            window, 9, 2,
            f"Dyraste produkt: {stats['most_expensive']['name']}"
        )
        add_text(
            window, 10, 2,
            f"Flest exemplar: {stats['most_stocked']['name']}"
        )

    add_text(window, 13, 2, "[ESC] Gå tillbaka")
    window.refresh()

    while window.getch() != 27:
        pass


def main(window):
    curses.curs_set(0)
    window.keypad(True)
    setup_colors()

    try:
        products = inventory.load_inventory()
    except RuntimeError as error:
        show_message(window, str(error), 4)
        return

    selected = 0

    while True:
        draw_inventory(window, products, selected)

        key = window.getch()

        if key == curses.KEY_UP:
            selected = max(0, selected - 1)

        elif key == curses.KEY_DOWN:
            selected = min(
                max(0, len(products) - 1), selected + 1
            )

        elif key in (10, 13, curses.KEY_ENTER):
            if products:
                deleted = show_details(
                    window, products[selected]
                )

                if deleted:
                    products.pop(selected)

                    if not inventory.save_inventory(products):
                        show_message(
                            window, "Kunde inte spara lagret.", 4
                        )

                    selected = min(
                        selected, max(0, len(products) - 1)
                    )

        elif key in (ord("n"), ord("N")):
            add_product(window, products)
            selected = max(0, len(products) - 1)

        elif key in (ord("s"), ord("S")):
            if inventory.save_inventory(products):
                show_message(window, "Lagret har sparats.")
            else:
                show_message(window, "Kunde inte spara lagret.", 4)

        elif key in (ord("t"), ord("T")):
            show_statistics(window, products)

        elif key == 27:
            if inventory.save_inventory(products):
                break
    
            show_message(
                window, "Kunde inte spara lagret.", 4
            )


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass