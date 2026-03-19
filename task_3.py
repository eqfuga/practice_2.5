import requests
import json
import sqlite3
from contextlib import contextmanager

DB_FILE = "currencies.db"

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS groups (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS group_currencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                group_id INTEGER,
                currency_code TEXT NOT NULL,
                FOREIGN KEY (group_id) REFERENCES groups (id) ON DELETE CASCADE,
                UNIQUE(group_id, currency_code)
            )
        ''')
        conn.commit()

def load_groups():
    groups = {}
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id, name FROM groups')
        group_rows = cursor.fetchall()
        
        for group in group_rows:
            cursor.execute('''
                SELECT currency_code FROM group_currencies 
                WHERE group_id = ?
            ''', (group['id'],))
            currencies = [row['currency_code'] for row in cursor.fetchall()]
            groups[group['name']] = currencies
    
    return groups

def save_groups(groups):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM group_currencies')
        cursor.execute('DELETE FROM groups')
        
        for group_name, currencies in groups.items():
            cursor.execute('INSERT INTO groups (name) VALUES (?)', (group_name,))
            group_id = cursor.lastrowid
            
            for currency in currencies:
                cursor.execute('''
                    INSERT INTO group_currencies (group_id, currency_code) 
                    VALUES (?, ?)
                ''', (group_id, currency))
        
        conn.commit()

def add_currency_to_group(group_name, currency_code):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT id FROM groups WHERE name = ?', (group_name,))
        group = cursor.fetchone()
        
        if group:
            group_id = group['id']
        else:
            cursor.execute('INSERT INTO groups (name) VALUES (?)', (group_name,))
            group_id = cursor.lastrowid
        
        try:
            cursor.execute('''
                INSERT INTO group_currencies (group_id, currency_code) 
                VALUES (?, ?)
            ''', (group_id, currency_code))
            conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

def remove_currency_from_group(group_name, currency_code):
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            DELETE FROM group_currencies 
            WHERE group_id = (SELECT id FROM groups WHERE name = ?) 
            AND currency_code = ?
        ''', (group_name, currency_code))
        conn.commit()
        return cursor.rowcount > 0

def get_currencies():
    try:
        response = requests.get("https://www.cbr-xml-daily.ru/daily_json.js")
        return response.json()['Valute']
    except:
        print("Ошибка получения данных!")
        return None

init_db()

groups = load_groups()

while True:
    print("\nМониторинг валют")
    print("1. Все валюты")
    print("2. Найти валюту по коду")
    print("3. Создать группу")
    print("4. Мои группы")
    print("5. Добавить валюту в группу")
    print("6. Удалить валюту из группы")
    print("0. Выход")
    
    choice = input("Выберите: ")
    
    if choice == '1':
        data = get_currencies()
        if data:
            for code, val in data.items():
                print(f"{code} - {val['Name']}: {val['Value']} руб.")
    
    elif choice == '2':
        data = get_currencies()
        if data:
            code = input("Введите код валюты: ").upper()
            if code in data:
                val = data[code]
                print(f"{code} - {val['Name']}: {val['Value']} руб.")
            else:
                print("Не найдено")
    
    elif choice == '3':
        name = input("Название группы: ")
        if name:
            if name not in groups:
                groups[name] = []
                save_groups(groups)
                print("Группа создана")
            else:
                print("Группа с таким названием уже существует")
    
    elif choice == '4':
        groups = load_groups()
        if groups:
            for g_name, g_list in groups.items():
                print(f"\n{g_name}: {g_list}")
        else:
            print("Нет групп")
    
    elif choice == '5':
        groups = load_groups()
        if not groups:
            print("Сначала создайте группу")
            continue
            
        print("Группы:", list(groups.keys()))
        g_name = input("Введите название группы: ")
        
        if g_name in groups:
            data = get_currencies()
            if data:
                code = input("Код валюты: ").upper()
                if code in data:
                    if add_currency_to_group(g_name, code):
                        groups = load_groups()
                        print("Добавлено")
                    else:
                        print("Эта валюта уже есть в группе")
                else:
                    print("Нет такой валюты")
        else:
            print("Нет такой группы")
    
    elif choice == '6':
        groups = load_groups()
        if not groups:
            print("Нет групп")
            continue
            
        print("Группы:", list(groups.keys()))
        g_name = input("Введите название группы: ")
        
        if g_name in groups and groups[g_name]:
            print(f"Валюты: {groups[g_name]}")
            code = input("Код валюты для удаления: ").upper()
            if code in groups[g_name]:
                if remove_currency_from_group(g_name, code):
                    groups = load_groups()
                    print("Удалено")
                else:
                    print("Ошибка при удалении")
            else:
                print("Нет такой валюты в группе")
        else:
            print("Группа пустая или не существует")
    
    elif choice == '0':
        print("Пока")
        break