import sys
from pathlib import Path

# 1. Добавляем корень проекта в пути поиска Python
sys.path.append(str(Path(__file__).resolve().parent.parent))

# 2. Принудительно загружаем файл .env из корневой папки
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(__file__).resolve().parent.parent / '.env')

# 3. Теперь импортируем нашу БД и модели
from src.database import SessionLocal
from src.models import Book, User, UserBook
from sqlalchemy import select


def fast_seed():
    session = SessionLocal()
    try:
        # Добавляем 20 новых книг
        books_data = [
            ("Дюна", "Фрэнк Герберт", "Фантастика", "Эпическая сага о пустынной планете."),
            ("Гарри Поттер и философский камень", "Джоан Роулинг", "Фэнтези", "Мальчик узнает, что он волшебник."),
            ("Шерлок Холмс", "Артур Конан Дойл", "Детектив", "Приключения знаменитого сыщика."),
            ("Хоббит", "Джон Толкин", "Фэнтези", "Путешествие Бильбо Бэггинса."),
            ("Марсианин", "Энди Вейер", "Фантастика", "Выживание на Марсе."),
            ("Убийство в Восточном экспрессе", "Агата Кристи", "Детектив", "Эркюль Пуаро ведет расследование."),
            ("451 градус по Фаренгейту", "Рэй Брэдбери", "Антиутопия", "Общество, где книги запрещены."),
            ("Властелин колец", "Джон Толкин", "Фэнтези", "Борьба с темным властелином."),
            ("Солярис", "Станислав Лем", "Фантастика", "Загадочная планета-океан."),
            ("Мастер и Маргарита", "Михаил Булгаков", "Классика", "Мистический роман."),
            ("Девушка с татуировкой дракона", "Стиг Ларссон", "Детектив", "Журналист и хакер ведут расследование."),
            ("Игра престолов", "Джордж Мартин", "Фэнтези", "Борьба за Железный трон."),
            ("Автостопом по галактике", "Дуглас Адамс", "Фантастика", "Юмористическое путешествие."),
            ("О дивный новый мир", "Олдос Хаксли", "Антиутопия", "Общество потребления."),
            ("Мертвые души", "Николай Гоголь", "Классика", "Похождения Чичикова."),
            ("Десять негритят", "Агата Кристи", "Детектив", "Загадочные убийства на острове."),
            ("Голодные игры", "Сьюзен Коллинз", "Фантастика", "Смертельная битва на выживание."),
            ("Ведьмак. Последнее желание", "Анджей Сапковский", "Фэнтези", "Приключения Геральта."),
            ("Отцы и дети", "Иван Тургенев", "Классика", "Конфликт поколений."),
            ("Мы", "Евгений Замятин", "Антиутопия", "Единое государство будущего."),
        ]

        added_count = 0
        for title, author, genre, annotation in books_data:
            existing = session.scalar(select(Book).where(Book.title == title))
            if not existing:
                new_book = Book(title=title, author=author, genre=genre, annotation=annotation)
                session.add(new_book)
                added_count += 1

        session.commit()
        print(f"[SUCCESS] Добавлено {added_count} новых книг!")


        user = session.scalar(select(User).where(User.username == "vika_reader"))
        if not user:
            user = session.scalars(select(User)).first()

        if user:
            books_for_user = session.scalars(select(Book).where(Book.genre != None).limit(3)).all()
            for book in books_for_user:
                ub_exist = session.get(UserBook, (user.user_id, book.book_id))
                if not ub_exist:
                    ub = UserBook(user_id=user.user_id, book_id=book.book_id, status="favorite")
                    session.add(ub)

            session.commit()
            print(f"[SUCCESS] 3 книги добавлены в списки пользователю '{user.username}'.")
        else:
            print("[WARNING] В базе нет пользователей!")

    finally:
        session.close()


if __name__ == "__main__":
    fast_seed()