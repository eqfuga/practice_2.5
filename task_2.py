import sqlite3

conn = sqlite3.connect('drink.db')
cursor = conn.cursor()

cursor.executescript('''
    CREATE TABLE IF NOT EXISTS alcohol (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        strength REAL,
        quantity REAL,
        price REAL
    );
    
    CREATE TABLE IF NOT EXISTS ingredient (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        quantity REAL,
        price REAL
    );
    
    CREATE TABLE IF NOT EXISTS cocktail (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        strength REAL,
        price REAL
    );
    
    CREATE TABLE IF NOT EXISTS cocktail_ing (
        cocktail_id INTEGER,
        type TEXT,
        item_id INTEGER,
        quantity REAL
    );
''')
conn.commit()

def add_alcohol():
    name = input("Название: ")
    strength = float(input("Крепость (%): "))
    quantity = float(input("Количество: "))
    price = float(input("Цена: "))
    cursor.execute("INSERT INTO alcohol VALUES (NULL,?,?,?,?)", (name, strength, quantity, price))
    conn.commit()
    print("OK")

def add_ingredient():
    name = input("Название: ")
    quantity = float(input("Количество: "))
    price = float(input("Цена: "))
    cursor.execute("INSERT INTO ingredient VALUES (NULL,?,?,?)", (name, quantity, price))
    conn.commit()
    print("OK")

def add_cocktail():
    name = input("Название коктейля: ")
    cursor.execute("INSERT INTO cocktail (name) VALUES (?)", (name,))
    cocktail_id = cursor.lastrowid
    
    total_strength = 0
    total_volume = 0
    total_cost = 0
    
    while True:
        print("1 - Алкоголь, 2 - Ингредиент, 0 - Стоп")
        choice = input(" ")
        if choice == "0":
            break
            
        item_id = int(input("ID: "))
        qty = float(input("Количество: "))
        
        if choice == "1":
            cursor.execute("SELECT strength, price FROM alcohol WHERE id=?", (item_id,))
            res = cursor.fetchone()
            if res:
                total_strength += res[0] * qty
                total_volume += qty
                total_cost += res[1] * qty
                cursor.execute("INSERT INTO cocktail_ing VALUES (?, 'alcohol', ?, ?)", (cocktail_id, item_id, qty))
        else:
            cursor.execute("SELECT price FROM ingredient WHERE id=?", (item_id,))
            res = cursor.fetchone()
            if res:
                total_volume += qty
                total_cost += res[0] * qty
                cursor.execute("INSERT INTO cocktail_ing VALUES (?, 'ingredient', ?, ?)", (cocktail_id, item_id, qty))
    
    if total_volume > 0:
        strength = (total_strength / total_volume)
        price = total_cost * 1.3
        cursor.execute("UPDATE cocktail SET strength=?, price=? WHERE id=?", (strength, price, cocktail_id))
        conn.commit()
        print(f"Коктейль добавлен. Крепость: {strength:.1f}%, Цена: {price:.2f}")

def sell():
    print("1 - Алкоголь, 2 - Коктейль")
    choice = input(" ")
    item_id = int(input("ID: "))
    qty = float(input("Количество: "))
    
    if choice == "1":
        cursor.execute("SELECT quantity, price FROM alcohol WHERE id=?", (item_id,))
        res = cursor.fetchone()
        if res and res[0] >= qty:
            cursor.execute("UPDATE alcohol SET quantity = quantity - ? WHERE id=?", (qty, item_id))
            print(f"Продано на {res[1] * qty} руб.")
        else:
            print("Недостаточно")
    else:
        cursor.execute("SELECT price FROM cocktail WHERE id=?", (item_id,))
        price = cursor.fetchone()[0]
        
        cursor.execute("SELECT type, item_id, quantity FROM cocktail_ing WHERE cocktail_id=?", (item_id,))
        ings = cursor.fetchall()
        
        enough = True
        for t, id_, need in ings:
            if t == "alcohol":
                cursor.execute("SELECT quantity FROM alcohol WHERE id=?", (id_,))
            else:
                cursor.execute("SELECT quantity FROM ingredient WHERE id=?", (id_,))
            if cursor.fetchone()[0] < need * qty:
                enough = False
                break
        
        if enough:
            for t, id_, need in ings:
                if t == "alcohol":
                    cursor.execute("UPDATE alcohol SET quantity = quantity - ? WHERE id=?", (need * qty, id_))
                else:
                    cursor.execute("UPDATE ingredient SET quantity = quantity - ? WHERE id=?", (need * qty, id_))
            print(f"Продано на {price * qty} руб.")
        else:
            print("Недостаточно ингредиентов")
    
    conn.commit()

def restock():
    print("1 - Алкоголь, 2 - Ингредиент")
    choice = input(" ")
    item_id = int(input("ID: "))
    qty = float(input("Количество: "))
    
    if choice == "1":
        cursor.execute("UPDATE alcohol SET quantity = quantity + ? WHERE id=?", (qty, item_id))
    else:
        cursor.execute("UPDATE ingredient SET quantity = quantity + ? WHERE id=?", (qty, item_id))
    conn.commit()
    print("OK")

def show_all():
    print("\nАлкоголь")
    for row in cursor.execute("SELECT * FROM alcohol"):
        print(f"{row[0]}: {row[1]}, {row[2]}%, {row[3]} шт, {row[4]} руб")
    
    print("\nИнгридиенты")
    for row in cursor.execute("SELECT * FROM ingredient"):
        print(f"{row[0]}: {row[1]}, {row[2]} шт, {row[3]} руб")
    
    print("\nКоктейли")
    for row in cursor.execute("SELECT * FROM cocktail"):
        print(f"{row[0]}: {row[1]}, {row[2]:.1f}%, {row[3]:.2f} руб")

while True:
    print("\n1 - Добавить алкоголь")
    print("2 - Добавить ингредиент")
    print("3 - Добавить коктейль")
    print("4 - Продажа")
    print("5 - Пополнение")
    print("6 - Показать всё")
    print("0 - Выход")
    
    cmd = input(" ")
    
    if cmd == "1":
        add_alcohol()
    elif cmd == "2":
        add_ingredient()
    elif cmd == "3":
        add_cocktail()
    elif cmd == "4":
        sell()
    elif cmd == "5":
        restock()
    elif cmd == "6":
        show_all()
    elif cmd == "0":
        conn.close()
        break
    else:
        print("Неверная команда")