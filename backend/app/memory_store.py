from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from chatkit.store import Store
from chatkit.types import Attachment, Page, ThreadItem, ThreadMetadata


class MemoryStore(Store[dict[str, Any]]):
    def __init__(self) -> None:
        self._threads: dict[str, ThreadMetadata] = {}
        self._items: dict[str, list[ThreadItem]] = {}
        self._attachments: dict[str, Attachment] = {}

    async def load_thread(
        self,
        thread_id: str,
        context: dict[str, Any] | None = None,
    ) -> ThreadMetadata:
        thread = self._threads.get(thread_id)
        if thread is None:
            raise ValueError(f"Thread {thread_id!r} not found")
        return thread

    async def save_thread(
        self,
        thread: ThreadMetadata,
        context: dict[str, Any] | None = None,
    ) -> None:
        self._threads[thread.id] = thread
        self._items.setdefault(thread.id, [])

    async def load_thread_items(
        self,
        thread_id: str,
        after: str | None = None,
        limit: int = 20,
        order: Literal["asc", "desc"] = "asc",
        context: dict[str, Any] | None = None,
    ) -> Page[ThreadItem]:
        items = list(self._items.get(thread_id, []))
        items.sort(key=lambda item: item.created_at)
        if order == "desc":
            items.reverse()

        if after is not None:
            after_index = next(
                (index for index, item in enumerate(items) if item.id == after),
                None,
            )
            if after_index is not None:
                items = items[after_index + 1 :]

        limited = items[:limit]
        has_more = len(items) > len(limited)
        next_after = limited[-1].id if has_more and limited else None
        return Page(data=limited, has_more=has_more, after=next_after)

    async def add_thread_item(
        self,
        thread_id: str,
        item: ThreadItem,
        context: dict[str, Any] | None = None,
    ) -> None:
        if thread_id not in self._threads:
            self._threads[thread_id] = ThreadMetadata(
                id=thread_id,
                created_at=datetime.now(tz=UTC),
            )
        self._items.setdefault(thread_id, []).append(item)

    async def save_item(
        self,
        item: ThreadItem,
        context: dict[str, Any] | None = None,
    ) -> None:
        thread_items = self._items.setdefault(item.thread_id, [])
        for index, existing in enumerate(thread_items):
            if existing.id == item.id:
                thread_items[index] = item
                break
        else:
            thread_items.append(item)

    async def load_item(
        self,
        item_id: str,
        context: dict[str, Any] | None = None,
    ) -> ThreadItem:
        for thread_items in self._items.values():
            for item in thread_items:
                if item.id == item_id:
                    return item
        raise ValueError(f"Item {item_id!r} not found")

    async def delete_thread(
        self,
        thread_id: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        self._threads.pop(thread_id, None)
        self._items.pop(thread_id, None)

    async def delete_thread_item(
        self,
        thread_id: str,
        item_id: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        if thread_id not in self._items:
            return
        self._items[thread_id] = [
            item for item in self._items[thread_id] if item.id != item_id
        ]

    async def load_threads(
        self,
        after: str | None = None,
        limit: int = 20,
        order: Literal["asc", "desc"] = "asc",
        context: dict[str, Any] | None = None,
    ) -> Page[ThreadMetadata]:
        threads = list(self._threads.values())
        threads.sort(key=lambda thread: thread.created_at)
        if order == "desc":
            threads.reverse()

        if after is not None:
            after_index = next(
                (index for index, thread in enumerate(threads) if thread.id == after),
                None,
            )
            if after_index is not None:
                threads = threads[after_index + 1 :]

        limited = threads[:limit]
        has_more = len(threads) > len(limited)
        next_after = limited[-1].id if has_more and limited else None
        return Page(data=limited, has_more=has_more, after=next_after)

    async def save_attachment(
        self,
        attachment: Attachment,
        context: dict[str, Any] | None = None,
    ) -> None:
        self._attachments[attachment.id] = attachment

    async def load_attachment(
        self,
        attachment_id: str,
        context: dict[str, Any] | None = None,
    ) -> Attachment:
        attachment = self._attachments.get(attachment_id)
        if attachment is None:
            raise ValueError(f"Attachment {attachment_id!r} not found")
        return attachment

    async def delete_attachment(
        self,
        attachment_id: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        self._attachments.pop(attachment_id, None)
