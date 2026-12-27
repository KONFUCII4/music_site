"""Скрипт начального наполнения базы данных демонстрационными данными."""
import secrets

from backend.app.auth import hash_password
from backend.app.database import get_connection, init_db


def main() -> None:
    init_db()
    conn = get_connection()

    if conn.execute("SELECT id FROM admins LIMIT 1").fetchone() is None:
        salt = secrets.token_hex(16)
        conn.execute(
            "INSERT INTO admins (username, password_hash, salt) VALUES (?,?,?)",
            ("admin", hash_password("admin123", salt), salt),
        )

    if conn.execute("SELECT id FROM groups LIMIT 1").fetchone() is None:
        conn.execute(
            "INSERT INTO groups (name, description, genre, founded) "
            "VALUES ('Группа «Восход»', "
            "'Рок-группа из Екатеринбурга. Играем в жанре классического рока с 2015 года.', "
            "'рок', '2015')"
        )
        group_id = conn.execute("SELECT id FROM groups").fetchone()["id"]
        members = [
            ("Алексей Гром", "вокал, ритм-гитара"),
            ("Дмитрий Ветров", "соло-гитара"),
            ("Игорь Северов", "бас-гитара"),
            ("Павел Лукин", "ударные"),
        ]
        for name, role in members:
            conn.execute(
                "INSERT INTO members (group_id, name, role) VALUES (?,?,?)",
                (group_id, name, role),
            )

    if conn.execute("SELECT id FROM news LIMIT 1").fetchone() is None:
        news_items = [
            ("Группа выпустила новый альбом",
             "Представляем альбом «Северный свет» — 12 треков, записанных "
             "в студении за лето 2026 года. Альбом уже доступен на стриминговых платформах."),
            ("Отчёт с весеннего тура",
             "Мы отыграли 8 концертов в шести городах. Спасибо всем, кто пришёл! "
             "Отчётные фотографии уже в разделе «Медиа»."),
            ("Анонс летнего фестиваля",
             "Группа станет хедлайнером городского рок-фестиваля в июле. "
             "Подробности и билеты — в разделе «Концерты»."),
        ]
        for index, (title, text) in enumerate(news_items):
            # Сдвиг даты публикации считается на стороне Python (безопасное целое число)
            offset_days = int(index * 7)
            conn.execute(
                f"INSERT INTO news (title, text, published_at) "
                f"VALUES (?, ?, datetime('now', '-{offset_days} days'))",
                (title, text),
            )

    if conn.execute("SELECT id FROM events LIMIT 1").fetchone() is None:
        events_data = [
            ("Концерт «Северный свет»", "Презентация нового альбома. В программе — весь альбом и хиты.",
             "Клуб «Подвал», Екатеринбург", "2026-06-14"),
            ("Отчётный концерт тура", "Большой концерт с световым и звуковым оборудованием.",
             "Парк культуры, Екатеринбург", "2026-08-22"),
            ("Фестиваль «Рок над Уралом»", "Хедлайнер главного дня фестиваля.",
             "Летний амфитеатр", "2026-07-11"),
        ]
        for title, desc, venue, date in events_data:
            cur = conn.execute(
                "INSERT INTO events (title, description, venue, event_date) VALUES (?,?,?,?)",
                (title, desc, venue, date),
            )
            event_id = cur.lastrowid
            conn.execute(
                "INSERT INTO tickets (event_id, type, price, quantity) VALUES (?, 'Стандартный', ?, 100)",
                (event_id, 800.0),
            )
            conn.execute(
                "INSERT INTO tickets (event_id, type, price, quantity) VALUES (?, 'VIP-ложа', ?, 20)",
                (event_id, 2500.0),
            )

    conn.commit()
    conn.close()
    print("База данных инициализирована. Администратор: admin / admin123")


if __name__ == "__main__":
    main()
