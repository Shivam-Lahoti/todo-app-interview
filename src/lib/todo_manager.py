from uuid import UUID
from sqlalchemy.orm import Session

from lib.db import SessionLocal
from lib.db_models import TodoORM
from lib.models import Todo, TodoWithChildren


class TodoManager:
    def __init__(self):
        pass

    def _db(self) -> Session:
        return SessionLocal()

    def add_todo(self, title: str, description: str, parent_uuid: UUID | None = None) -> Todo:
        db = self._db()
        try:
            if parent_uuid:
                parent = db.query(TodoORM).filter(TodoORM.uuid == str(parent_uuid)).first()
                if not parent:
                    raise ValueError(f"Parent todo with uuid {parent_uuid} does not exist.")

            todo = TodoORM(
                title=title,
                description=description,
                parent_uuid=str(parent_uuid) if parent_uuid else None
            )

            db.add(todo)
            db.commit()
            db.refresh(todo)

            return Todo(
                uuid=UUID(todo.uuid),
                title=todo.title,
                description=todo.description,
                parent_uuid=UUID(todo.parent_uuid) if todo.parent_uuid else None
            )
        finally:
            db.close()

    def try_get_todo_by_uuid(self, todo_uuid: UUID, with_children: bool = False):
        db = self._db()
        try:
            todo = db.query(TodoORM).filter(TodoORM.uuid == str(todo_uuid)).first()
            if not todo:
                return None

            base = Todo(
                uuid=UUID(todo.uuid),
                title=todo.title,
                description=todo.description,
                parent_uuid=UUID(todo.parent_uuid) if todo.parent_uuid else None
            )

            if not with_children:
                return base

            children = [
                UUID(child.uuid)
                for child in db.query(TodoORM).filter(TodoORM.parent_uuid == todo.uuid).all()
            ]

            twc = TodoWithChildren.model_validate(base.model_dump())
            twc.children.extend(children)
            return twc
        finally:
            db.close()

    def get_all_todos(self):
        db = self._db()
        try:
            todos = db.query(TodoORM).all()
            return [
                Todo(
                    uuid=UUID(t.uuid),
                    title=t.title,
                    description=t.description,
                    parent_uuid=UUID(t.parent_uuid) if t.parent_uuid else None
                )
                for t in todos
            ]
        finally:
            db.close()

    def remove_todo(self, todo_uuid: UUID) -> bool:
        db = self._db()
        try:
            todo = db.query(TodoORM).filter(TodoORM.uuid == str(todo_uuid)).first()
            if not todo:
                return False

            db.delete(todo)
            db.commit()
            return True
        finally:
            db.close()
