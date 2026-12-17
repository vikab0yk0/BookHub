from typing import List
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from src.models.user_book import UserBook


class UserBookRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_to_list(self, user_id: int, book_id: int, status: str) -> UserBook:
        existing = self.session.scalar(
            select(UserBook).where(
                UserBook.user_id == user_id,
                UserBook.book_id == book_id,
            )
        )
        if existing:
            existing.status = status
            user_book = existing
        else:
            user_book = UserBook(user_id=user_id, book_id=book_id, status=status)
            self.session.add(user_book)

        self.session.commit()
        self.session.refresh(user_book)
        return user_book

    def get_user_books(self, user_id: int, status: str = None) -> List[UserBook]:
        stmt = (
            select(UserBook)
            .where(UserBook.user_id == user_id)
            .options(selectinload(UserBook.book))
        )
        if status:
            stmt = stmt.where(UserBook.status == status)
        return list(self.session.scalars(stmt).all())

    def remove(self, user_id: int, book_id: int) -> bool:
        user_book = self.session.scalar(
            select(UserBook).where(
                UserBook.user_id == user_id,
                UserBook.book_id == book_id,
            )
        )
        if not user_book:
            return False
        self.session.delete(user_book)
        self.session.commit()
        return True