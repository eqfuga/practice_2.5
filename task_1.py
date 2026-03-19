import sqlite3

class Student:
    def __init__(self, name, surname, patronymic, group, grades):
        self.name = name
        self.surname = surname
        self.patronymic = patronymic
        self.group = group
        self.grades = grades

conn = sqlite3.connect('students.db')
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT, surname TEXT, patronymic TEXT,
        group_name TEXT, grade1 INTEGER, grade2 INTEGER, 
        grade3 INTEGER, grade4 INTEGER
    )
''')
conn.commit()

def input_grade(prompt):
    while True:
        try:
            grade = int(input(prompt))
            if 1 <= grade <= 5:
                return grade
            else:
                print("Оценка должна быть от 1 до 5!")
        except ValueError:
            print("Введите число от 1 до 5!")

def add_student():
    print("\nДобавление студента")
    name = input("Имя: ")
    surname = input("Фамилия: ")
    patronymic = input("Отчество: ")
    group = input("Группа: ")
    
    grades = []
    for i in range(4):
        grade = input_grade(f"Оценка {i+1} (1-5): ")
        grades.append(grade)
    
    student = Student(name, surname, patronymic, group, grades)

    cursor.execute('''
        INSERT INTO students (name, surname, patronymic, group_name, grade1, grade2, grade3, grade4)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (student.name, student.surname, student.patronymic, student.group, *student.grades))
    conn.commit()
    print("Студент добавлен")

def show_all():
    cursor.execute('SELECT * FROM students')
    students_data = cursor.fetchall()
    
    if not students_data:
        print("\nСписок пуст")
        return
    
    print("\nВсе студенты")
    for s in students_data:
        print(f"ID: {s[0]}, {s[1]} {s[2]} {s[3]}, Группа: {s[4]}")

def show_one():
    try:
        id = int(input("Введите ID студента: "))
        cursor.execute('SELECT * FROM students WHERE id = ?', (id,))
        s = cursor.fetchone()
        
        if s:
            grades = [s[5], s[6], s[7], s[8]]
            student = Student(s[1], s[2], s[3], s[4], grades)

            avg = sum(student.grades) / 4
            
            print(f"\nФИО: {student.surname} {student.name} {student.patronymic}")
            print(f"Группа: {student.group}")
            print(f"Оценки: {student.grades}")
            print(f"Средний балл: {avg:.2f}")
        else:
            print("Студент не найден")
    except:
        print("Ошибка ввода")

def edit_student():
    try:
        id = int(input("Введите ID студента: "))
        cursor.execute('SELECT * FROM students WHERE id = ?', (id,))
        s = cursor.fetchone()
        
        if s:
            print("Оставьте пустым, если не хотите менять")
            name = input(f"Имя ({s[1]}): ") or s[1]
            surname = input(f"Фамилия ({s[2]}): ") or s[2]
            patronymic = input(f"Отчество ({s[3]}): ") or s[3]
            group = input(f"Группа ({s[4]}): ") or s[4]
            
            grades = []
            for i in range(4):
                g = input(f"Оценка {i+1} ({s[5+i]}): ")
                if g:
                    while True:
                        try:
                            new_grade = int(g)
                            if 1 <= new_grade <= 5:
                                grades.append(new_grade)
                                break
                            else:
                                print("Оценка должна быть от 1 до 5!")
                                g = input(f"Оценка {i+1} (1-5): ")
                        except ValueError:
                            print("Введите число от 1 до 5!")
                            g = input(f"Оценка {i+1} (1-5): ")
                else:
                    grades.append(s[5+i])
            
            student = Student(name, surname, patronymic, group, grades)
            
            cursor.execute('''
                UPDATE students SET name=?, surname=?, patronymic=?, group_name=?, 
                grade1=?, grade2=?, grade3=?, grade4=? WHERE id=?
            ''', (student.name, student.surname, student.patronymic, student.group, 
                  *student.grades, id))
            conn.commit()
            print("Данные обновлены")
        else:
            print("Студент не найден")
    except:
        print("Ошибка ввода")

def delete_student():
    try:
        id = int(input("Введите ID студента: "))
        confirm = input(f"Удалить студента с ID {id}? (д/н): ")
        
        if confirm.lower() == 'д':
            cursor.execute('DELETE FROM students WHERE id = ?', (id,))
            conn.commit()
            print("Студент удален")
        else:
            print("Удаление отменено")
    except:
        print("Ошибка ввода")

def group_avg():
    group = input("Введите название группы: ")
    cursor.execute('SELECT grade1, grade2, grade3, grade4 FROM students WHERE group_name = ?', (group,))
    grades_data = cursor.fetchall()
    
    if grades_data:
        total = 0
        count = 0
        for g in grades_data:
            total += sum(g)
            count += 4
        print(f"Средний балл группы {group}: {total/count:.2f}")
    else:
        print("В группе нет студентов")

while True:
    print("\n1 - Добавить студента")
    print("2 - Все студенты")
    print("3 - Найти студента")
    print("4 - Редактировать")
    print("5 - Удалить")
    print("6 - Средний балл группы")
    print("7 - Выход")
    
    choice = input("Выберите: ")
    
    if choice == '1': add_student()
    elif choice == '2': show_all()
    elif choice == '3': show_one()
    elif choice == '4': edit_student()
    elif choice == '5': delete_student()
    elif choice == '6': group_avg()
    elif choice == '7': 
        conn.close()
        print("Пока")
        break
    else:
        print("Неверный выбор")