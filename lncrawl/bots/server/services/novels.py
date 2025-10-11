# lncrawl/bots/server/services/novels.py
from typing import TYPE_CHECKING, List, Optional

from sqlmodel import select

from ..exceptions import ConflictError, NotFoundError
# FIX: Import from the consolidated _base.py
from ..models._base import Novel, NovelCreate, NovelUpdate
from ..models.pagination import Page

if TYPE_CHECKING:
    from ..context import ServerContext


class NovelService:
    def __init__(self, context: "ServerContext"):
        self.context = context

    async def get_novels(self) -> Page[Novel]:
        query = select(Novel).order_by(Novel.last_updated.desc())
        return await self.context.db.paginate(query)

    async def create_novel(self, novel_create: NovelCreate) -> Novel:
        # check for existing novel
        query = select(Novel).where(
            Novel.lang == novel_create.lang, Novel.title == novel_create.title
        )
        result = await self.context.db.exec(query)
        if result.first():
            raise ConflictError("Novel already exists")

        db_novel = Novel.from_orm(novel_create)
        self.context.db.add(db_novel)
        await self.context.db.commit()
        await self.context.db.refresh(db_novel)
        return db_novel

    async def get_novel(self, novel_id: int) -> Optional[Novel]:
        query = select(Novel).where(Novel.id == novel_id)
        result = await self.context.db.exec(query)
        novel = result.first()
        if not novel:
            raise NotFoundError("Novel not found")
        return novel

    async def update_novel(self, novel_id: int, novel_update: NovelUpdate) -> Novel:
        db_novel = await self.get_novel(novel_id)
        if not db_novel:
            raise NotFoundError("Novel not found")

        for key, value in novel_update.dict(exclude_unset=True).items():
            setattr(db_novel, key, value)

        self.context.db.add(db_novel)
        await self.context.db.commit()
        await self.context.db.refresh(db_novel)
        return db_novel

    async def delete_novel(self, novel_id: int):
        db_novel = await self.get_novel(novel_id)
        if not db_novel:
            raise NotFoundError("Novel not found")

        await self.context.db.delete(db_novel)
        await self.context.db.commit()
