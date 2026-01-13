import uuid
from sqlalchemy import Column, String, Text, ForeignKey, Index
from sqlalchemy.orm import relationship

from lib.db import Base


class TodoORM(Base):
    __tablename__ = "todos"

    uuid = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(Text, nullable=False)
    description = Column(Text, nullable=False)

    parent_uuid = Column(
        String(36),
        ForeignKey("todos.uuid", ondelete="CASCADE"),
        nullable=True
    )

    children = relationship(
        "TodoORM",
        cascade="all, delete",
        passive_deletes=True
    )


# Indexes
Index("idx_todo_parent_uuid", TodoORM.parent_uuid)
Index("idx_todo_title", TodoORM.title)
