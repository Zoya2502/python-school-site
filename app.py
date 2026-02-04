from flask import Flask, render_template, request, jsonify
import sys
import io
import random

app = Flask(__name__)

# --- ГЕНЕРАТОРЫ ДАННЫХ ДЛЯ ЗАДАЧ ЕГЭ ---
# (эти функции оставляем как есть)
def generate_task_16_data():
    data = [random.randint(-10000, 10000) for _ in range(100)]
    count = 0
    max_sum = -20001
    for i in range(len(data) - 1):
        if data[i] % 3 == 0 or data[i+1] % 3 == 0:
            count += 1
            max_sum = max(max_sum, data[i] + data[i+1])
    initial_code = f"# Данные из файла 17.txt загружены в список data:\ndata = {data}\n\n# Пишите решение ниже\n"
    expected_output = f"{count} {max_sum}"
    return initial_code, expected_output
def generate_task_17_data():
    s = "".join(random.choices('XYZ', k=200))
    max_len = 1 if s else 0
    cur_len = 1
    for i in range(1, len(s)):
        if s[i] != s[i-1]:
            cur_len += 1
        else:
            max_len = max(max_len, cur_len)
            cur_len = 1
    max_len = max(max_len, cur_len)
    initial_code = f"# Данные из файла 24.txt считаны в строку s:\ns = '{s}'\n\n# Пишите решение ниже\n"
    expected_output = str(max_len)
    return initial_code, expected_output
def generate_task_18_data():
    S = random.randint(30000, 50000)
    N = 100
    files = sorted([random.randint(50, 1000) for _ in range(N)])
    current_sum, count, saved_files = 0, 0, []
    for f in files:
        if current_sum + f <= S:
            current_sum += f
            count += 1
            saved_files.append(f)
        else: break
    max_file = saved_files[-1] if saved_files else 0
    remaining_space = S - (current_sum - max_file)
    for f in files[count:]:
        if f <= remaining_space: max_file = f
    file_content = f"{S} {N}\n" + "\n".join(map(str, files))
    initial_code = f'# Содержимое файла 26.txt:\ns = """{file_content}"""\n\n# 1. Сначала нужно разбить строку на числа (split)\n'
    expected_output = f"{count} {max_file}"
    return initial_code, expected_output

# --- БАЗА ДАННЫХ ЗАДАЧ ---
task16_code, task16_ans = generate_task_16_data()
task17_code, task17_ans = generate_task_17_data()
task18_code, task18_ans = generate_task_18_data()

TASKS = [
    # ... (Весь список из 19 задач, как в прошлом ответе)
    {"id": 1, "title": "1. Hello World", "description": "Напишите программу, которая выводит фразу: Hello Python", "initial_code": "", "expected_output": "Hello Python", "explanation": "print('Hello Python')"},
    {"id": 2, "title": "2. Простая арифметика", "description": "Посчитайте и выведите результат выражения: (25 + 15) * 3 - 10", "initial_code": "", "expected_output": "110", "explanation": "print((25 + 15) * 3 - 10)"},
    {"id": 3, "title": "3. Переменные", "description": "Дано: a = 4, b = 6. Вычислите периметр (P) прямоугольника и выведите его.", "initial_code": "a = 4\nb = 6\n", "expected_output": "20", "explanation": "P = (a + b) * 2"},
    {"id": 4, "title": "4. Типы данных", "description": "Дана строка s = '2024'. Преобразуйте её в число, вычтите 24 и выведите результат.", "initial_code": "s = '2024'\n", "expected_output": "2000", "explanation": "n = int(s)\nprint(n - 24)"},
    {"id": 5, "title": "5. Условный оператор", "description": "В переменной x лежит число 15. Если оно делится на 3, выведите 'Div3', иначе 'No'.", "initial_code": "x = 15\n", "expected_output": "Div3", "explanation": "if x % 3 == 0:..."},
    {"id": 6, "title": "6. Цикл for (сумма)", "description": "Найдите сумму всех целых чисел от 1 до 100 включительно.", "initial_code": "", "expected_output": "5050", "explanation": "sum = 0\nfor i in range(1, 101):..."},
    {"id": 7, "title": "7. Генерация списка", "description": "Создайте список квадратов чисел от 1 до 5: [1, 4, 9, 16, 25].", "initial_code": "squares = []\n", "expected_output": "[1, 4, 9, 16, 25]", "explanation": "squares.append(i**2)"},
    {"id": 8, "title": "8. Поиск в списке", "description": "В списке numbers найдите количество чисел, равных 5.", "initial_code": "numbers = [1, 5, 2, 5, 5, 3, 4]\n", "expected_output": "3", "explanation": "count = 0..."},
    {"id": 9, "title": "9. Строки и срезы", "description": "Дана строка 'Abrakadabra'. Выведите её задом наперед.", "initial_code": "s = 'Abrakadabra'\n", "expected_output": "arbadakarbA", "explanation": "print(s[::-1])"},
    {"id": 10, "title": "10. While", "description": "Найдите минимальную степень двойки, которая больше 1000.", "initial_code": "n = 1\n", "expected_output": "1024", "explanation": "while n <= 1000: n *= 2"},
    {"id": 11, "title": "11. Делители числа", "description": "Напишите код, который находит все натуральные делители числа 30.", "initial_code": "n = 30\ndivs = []\n", "expected_output": "[1, 2, 3, 5, 6, 10, 15, 30]", "explanation": "if n % i == 0: divs.append(i)"},
    {"id": 12, "title": "12. Максимум в списке", "description": "Без использования max() найдите самое большое число в списке.", "initial_code": "nums = [4, 10, 2, 15, 7]\n", "expected_output": "15", "explanation": "mx = nums[0]..."},
    {"id": 13, "title": "13. Функции", "description": "Напишите функцию is_even(n), возвращающую True, если число четное.", "initial_code": "def is_even(n):\n    pass\n\nprint(is_even(10))", "expected_output": "True", "explanation": "return n % 2 == 0"},
    {"id": 14, "title": "14. Методы строк", "description": "Посчитайте, сколько раз слово 'python' встречается в тексте.", "initial_code": "text = 'Python is cool. I love python.'\n", "expected_output": "2", "explanation": "text.lower().count('python')"},
    {"id": 15, "title": "15. Сортировка", "description": "Отсортируйте список по возрастанию любым способом.", "initial_code": "a = [5, 2, 9, 1]\n", "expected_output": "[1, 2, 5, 9]", "explanation": "a.sort()"},
    { "id": 16, "title": "16. Задание 17 (Числа)", "description": "В файле содержится последовательность целых чисел. Определите количество пар элементов последовательности, в которых хотя бы одно число делится на 3, затем максимальную из сумм элементов таких пар. (Пара - два идущих подряд элемента).", "initial_code": task16_code, "expected_output": task16_ans, "explanation": "1. Перебор пар: for i in range(len(data) - 1)\n2. Условие: data[i] % 3 == 0 or data[i+1] % 3 == 0\n3. Если True: count += 1, ищем max(сумма)" },
    { "id": 17, "title": "17. Задание 24 (Строки)", "description": "Текстовый файл состоит из символов X, Y и Z. Определите максимальное количество идущих подряд символов, среди которых каждые два соседних различны.", "initial_code": task17_code, "expected_output": task17_ans, "explanation": "1. Сравниваем s[i] и s[i-1].\n2. Если s[i] != s[i-1], то длина цепочки +1.\n3. Иначе цепочка обрывается (длина = 1)." },
    { "id": 18, "title": "18. Задание 26 (Архив)", "description": "По информации об объёме файлов и свободном месте определите макс. число пользователей, чьи файлы можно сохранить, и макс. размер файла одного из них.", "initial_code": task18_code, "expected_output": task18_ans, "explanation": "1. Сортируем файлы по возрастанию.\n2. Берем самые маленькие, пока влезают в S (жадный алгоритм).\n3. Для макс. файла: убираем последний взятый и пробуем взять файл побольше из оставшихся." },
    { "id": 19, "title": "19. Задание 27A (Пары)", "description": "Имеется набор из пар чисел. Необходимо выбрать из каждой пары ровно одно число так, чтобы сумма всех выбранных чисел НЕ делилась на 3 и была максимально возможной.", "initial_code": "# Содержимое файла 27A.txt:\ns = \"\"\"6\n1 3\n5 12\n6 9\n5 4\n3 3\n1 1\"\"\"\n\n# 1. Разбейте строку s на строки (split)\n# 2. Прочитайте N, затем идите циклом по парам\n", "expected_output": "32", "explanation": "1. Считаем сумму максимумов всех пар.\n2. Если сумма кратна 3, нужно заменить одно число.\n3. Ищем пару с минимальной разностью, которая не кратна 3, и вычитаем эту разность." }
]

# --- ВОТ ЧТО ПРОПАЛО: ВОЗВРАЩАЕМ СПРАВОЧНИК ---
MATERIALS = {
    "1. Введение": """<p>Python (Пайтон) — это мощный язык программирования. Он читается почти как обычный английский текст.</p><h3>Основные команды</h3><ul><li><code>print("Текст")</code> — выводит сообщение на экран (консоль). Это основной способ увидеть результат работы программы.</li><li><code>input()</code> — запрашивает данные у пользователя. Внимание: результат всегда будет <b>строкой</b>!</li></ul><h3>Комментарии</h3><p>Всё, что написано после знака решетки <code>#</code>, игнорируется компьютером. Это заметки для программиста.</p><pre>print(5) # Это выведет 5</pre>""",
    "2. Переменные": """<p>Переменные — это коробки с именами, в которых хранятся данные. В Python не нужно заранее объявлять тип переменной, он определяется автоматически.</p><h3>Типы данных</h3><ul><li><b>int</b> (Integer) — целые числа: <code>a = 5</code></li><li><b>float</b> — дробные числа: <code>b = 3.14</code> (обязательно через точку!)</li><li><b>str</b> (String) — строки: <code>s = "Привет"</code> (в кавычках)</li><li><b>bool</b> — логика: <code>True</code> (правда) или <code>False</code> (ложь)</li></ul><p>Чтобы превратить строку "10" в число 10, используйте <code>int("10")</code>.</p>""",
    "3. Условия (If/Else)": """<p>Программы часто должны делать выбор. Для этого используется конструкция <code>if</code> (если).</p><pre>age = 18\nif age >= 18:\n    print("Доступ разрешен")\nelse:\n    print("Рано")</pre><p><b>Важно:</b> В Python отступы (4 пробела) обязательны! Они показывают, какой код относится к условию.</p><p>Если условий много, используйте <code>elif</code> (иначе если).</p>""",
    "4. Циклы": """<p>Циклы позволяют повторять одно и то же действие много раз.</p><h3>Цикл For (для счетчика)</h3><p>Идеален, когда мы знаем, сколько раз нужно повторить.</p><pre># range(5) создаст числа 0, 1, 2, 3, 4\nfor i in range(5): \n    print(i)</pre><h3>Цикл While (пока)</h3><p>Работает до тех пор, пока условие истинно.</p><pre>x = 10\nwhile x > 0:\n    print(x)\n    x = x - 1</pre>""",
    "5. Списки (Массивы)": """<p>Список хранит множество элементов под одним именем.</p><pre>fruits = ["apple", "banana", "orange"]\nprint(fruits[0])  # Выведет "apple"</pre><p>Нумерация всегда начинается с НУЛЯ!</p><h3>Полезные методы:</h3><ul><li><code>len(list)</code> — узнать длину списка.</li><li><code>list.append(x)</code> — добавить элемент x в конец.</li><li><code>sum(list)</code> — сумма всех чисел в списке.</li><li><code>min(list)</code> / <code>max(list)</code> — поиск минимума и максимума.</li></ul>""",
    "6. Строки": """<p>Строка — это тоже последовательность символов, похожая на список.</p><pre>s = "Hello"\nprint(s[0])   # 'H'\nprint(s[-1])  # 'o' (последний символ)</pre><h3>Срезы (Slicing)</h3><p>Позволяют взять кусок строки: <code>s[старт : конец]</code></p><pre>s[1:4] # ell (символы с 1 по 3 включительно)</pre><h3>Методы строк</h3><ul><li><code>s.count('a')</code> — сколько раз встречается буква 'a'.</li><li><code>s.find('a')</code> — на каком месте стоит первая 'a'.</li><li><code>s.replace('a', 'b')</code> — заменить все 'a' на 'b'.</li><li><code>s.split()</code> — разбить строку на список слов.</li></ul>"""
}


# --- ОСТАЛЬНОЙ КОД FLASK (без изменений) ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/materials')
def materials_page():
    return render_template('materials.html', materials=MATERIALS)

@app.route('/solve')
def solve_menu():
    task_id = request.args.get('id')
    if task_id:
        task = next((t for t in TASKS if t['id'] == int(task_id)), None)
        next_task = next((t for t in TASKS if t['id'] == int(task_id) + 1), None)
        return render_template('solve.html', task=task, materials=MATERIALS, next_id=next_task['id'] if next_task else None)
    return render_template('solve.html', task=None, tasks_list=TASKS, materials=MATERIALS)

@app.route('/run_code', methods=['POST'])
def run_code():
    code = request.json.get('code')
    old_stdout = sys.stdout
    new_stdout = io.StringIO()
    sys.stdout = new_stdout
    error = None
    output = ""
    try:
        exec(code, {})
        output = new_stdout.getvalue().strip()
    except Exception as e:
        error = str(e)
    finally:
        sys.stdout = old_stdout
    return jsonify({'output': output, 'error': error})

@app.route('/check_solution', methods=['POST'])
def check_solution():
    user_output = request.json.get('output')
    task_id = request.json.get('task_id')
    task = next((t for t in TASKS if t['id'] == int(task_id)), None)
    if task:
        clean_user = str(user_output).replace(" ", "").replace("\n", "").replace("\r", "").strip()
        clean_expected = str(task['expected_output']).replace(" ", "").replace("\n", "").replace("\r", "").strip()
        if clean_user == clean_expected:
            return jsonify({'correct': True})
        else:
            return jsonify({'correct': False, 'expected': task['expected_output']})
    return jsonify({'correct': False, 'expected': "Ошибка ID"})

if __name__ == '__main__':
    app.run(debug=True)