from datetime import date, timedelta

try:
    import psycopg2
except ImportError:
    psycopg2 = None

SQL_REQUESTS = """
SELECT r.request_id, r.device_type, r.model, r.problem, r.status,
       r.start_date, r.completion_date, r.master_id, m.full_name, c.full_name,
       (SELECT string_agg(message, '; ') FROM comments WHERE request_id = r.request_id)
FROM requests r
LEFT JOIN users m ON m.user_id = r.master_id
JOIN users c ON c.user_id = r.client_id
ORDER BY r.request_id
"""


def days_ago(days):
    return date.today() - timedelta(days=days)


def get_demo_requests():
    # (id, тип, модель, проблема, статус, дата подачи, дата завершения, id мастера, мастер, клиент, комментарии)
    return [
        (1, "Холодильник", "Bosch KGN39", "Не включается компрессор", "В процессе ремонта", days_ago(45), None, 1, "Петров А.С.", "Иванова Е.В.", "Заказана плата"),
        (2, "Стиральная машина", "LG F2J3", "Не сливает воду", "Новая заявка", days_ago(3), None, None, None, "Морозов Д.А.", None),
        (3, "Телевизор", "Samsung UE50", "Нет изображения", "Готова к выдаче", days_ago(60), days_ago(20), 2, "Соколова М.И.", "Волкова А.Н.", "Заменена подсветка"),
        (4, "Микроволновка", "Panasonic NN", "Не греет", "Готова к выдаче", days_ago(10), days_ago(2), 1, "Петров А.С.", "Иванова Е.В.", None),
        (5, "Пылесос", "Dyson V8", "Слабая тяга", "Новая заявка", days_ago(35), None, None, None, "Морозов Д.А.", None),
        (6, "Посудомойка", "Electrolux ESF9", "Не набирает воду", "В процессе ремонта", days_ago(12), None, 3, "Кузнецов О.П.", "Волкова А.Н.", "Проверяем клапан"),
    ]


class DbManager:
    def connect(self):
        try:
            return psycopg2.connect(database="technoservice_db", user="postgres",
                                    port="5432", host="localhost", password="1234")
        except Exception as e:
            print(f"Не удалось подключиться к БД: {e}")

    def get_requests(self):
        conn = self.connect() if psycopg2 else None
        if conn is None:
            return get_demo_requests()
        cursor = conn.cursor()
        cursor.execute(SQL_REQUESTS)
        requests = cursor.fetchall()
        conn.close()
        return requests


db_manager = DbManager()