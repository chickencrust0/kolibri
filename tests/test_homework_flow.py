import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

from bot.fsm import FSMContext
from database import Database
from main import build_dispatcher
from impulse_client import ImpulseCRMClient


class BotWorkflowTest(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Database(str(Path(tmp.name) / "school.sqlite"))
        for uid, cid, role in [(10, 100, "teacher"), (20, 200, "parent"),
                               (21, 201, "parent"), (30, 0, "manager")]:
            self.db.link_user(uid, cid, role, "", role)
            await FSMContext(uid).clear()
        self.bot = AsyncMock()
        self.bot.send_message.return_value = {"message": {"body": {"mid": "reply"}}}
        self.cache = Mock()
        self.cache.covers.return_value = True
        self.cache.get_lessons.return_value = []
        self.cache.get_lesson.return_value = {
            "id": "7:2030-05-01", "date": "2030-05-01", "teacher_ids": [100],
            "customer_ids": [200, 201], "topic": "Циклы",
        }
        self.cache.patch_lesson = AsyncMock()
        self.dp = build_dispatcher(self.bot, self.db, AsyncMock(), self.cache, None)
        self.lesson = "7:2030-05-01"
        self.delay = patch("settings.MAX_SEND_DELAY", 0)
        self.delay.start()
        self.addCleanup(self.delay.stop)

    async def click(self, uid, payload):
        await self.dp.feed_update({"update_type": "message_callback",
                                  "callback": {"user": {"user_id": uid}, "payload": payload},
                                  "message": {"body": {"mid": "menu"}}})

    async def send(self, uid, mid, text, attachments=()):
        await self.dp.feed_update({"update_type": "message_created", "message": {
            "sender": {"user_id": uid}, "body": {"mid": mid, "text": text,
                                                "attachments": list(attachments)}}})

    async def test_private_homework_visible_with_all_files_and_caption(self):
        await self.click(10, f"hw_one:{self.lesson}:200")
        photo = {"type": "image", "payload": {"token": "photo"}}
        file = {"type": "file", "filename": "task.pdf", "payload": {"token": "doc"}}
        await asyncio.gather(self.send(10, "a", "Прочитать <главу>", [photo, photo]),
                             self.send(10, "b", "", [file]))
        await self.send(10, "b", "", [file])
        self.assertEqual([], self.db.get_homework_files(self.lesson))
        draft = (await FSMContext(10).get_data())["draft"]
        await self.click(10, f"hw_publish:{draft}")
        self.assertEqual(["photo.jpg", "photo.jpg", "task.pdf"],
                         [f["file_name"] for f in self.db.get_homework_files(self.lesson, 200)])
        self.assertEqual([], self.db.published_lessons(201))
        await self.click(20, "menu:parent:homework")
        calls = [call.kwargs for call in self.bot.send_message.await_args_list
                 if call.kwargs.get("user_id") == 20 and call.kwargs.get("attachments")]
        self.assertEqual(["image", "image", "file"], [c["attachments"][0]["type"] for c in calls])
        self.assertIn("Прочитать <главу>", calls[0]["text"])
        await self.click(21, "menu:parent:homework")
        self.assertIn("Пока нет", self.bot.send_message.await_args.kwargs["text"])

    async def test_discard_and_start_interrupt_without_publishing(self):
        await self.click(10, f"hw_all:{self.lesson}")
        await self.send(10, "m", "draft")
        draft = (await FSMContext(10).get_data())["draft"]
        await self.click(10, f"hw_discard:{draft}")
        await self.click(10, f"hw_all:{self.lesson}")
        await self.send(10, "cmd", "/start")
        self.assertIsNone(await FSMContext(10).get_state())
        self.assertEqual("", self.db.get_lesson_homework(self.lesson, 200))

    async def test_broadcast_caption_and_photo_in_one_recipient_message(self):
        self.bot.upload_from_url.return_value = "stored"
        await self.click(30, "menu:manager:broadcast")
        await self.send(30, "pic", "Фото <класса>", [
            {"type": "image", "payload": {"token": "incoming", "url": "https://example.test/photo"}}])
        draft = (await FSMContext(30).get_data())["broadcast_id"]
        await self.click(30, f"broadcast:teacher:{draft}")
        self.bot.send_message.assert_any_await(user_id=10, text="Фото <класса>",
            fmt=None, attachments=[{"type": "image", "payload": {"token": "stored"}}])
        self.bot.upload_from_url.assert_awaited_once()

    async def test_manager_calendar_month_and_both_dates(self):
        await self.click(30, "menu:manager:summary")
        await self.click(30, "date:manager:from:month:2028-02-01")
        buttons = self.bot.edit_message.await_args.kwargs["attachments"][0]["payload"]["buttons"]
        self.assertTrue(any(b["payload"].endswith("pick:2028-02-29") for row in buttons for b in row))
        await self.click(30, "date:manager:from:pick:2028-02-29")
        self.assertEqual("2028-02-29", (await FSMContext(30).get_data())["date_from"])
        await self.click(30, "date:manager:to:pick:2028-03-01")
        self.cache.get_lessons.assert_called_once_with(teacher_id=None, customer_id=None,
                                                     date_from="2028-02-29", date_to="2028-03-01")

    def test_crm_group_schedule_teacher_references(self):
        client = object.__new__(ImpulseCRMClient)
        self.assertEqual([12, 34], client._schedule_teacher_ids(
            {"teacher1": {"id": 12}, "teacher2": {"id": 34}, "group": {"id": 4}}))
        self.assertEqual([12], client._schedule_teacher_ids({"group": {"teacher1": {"id": 12}}}))

    async def test_video_caption_survives_publication(self):
        await self.click(10, f"hw_all:{self.lesson}")
        await self.send(10, "clip", "Посмотрите разбор", [
            {"type": "video", "payload": {"token": "clip", "url": "https://example.test/clip"}}])
        self.bot.upload_from_url.assert_not_awaited()
        draft = (await FSMContext(10).get_data())["draft"]
        await self.click(10, f"hw_publish:{draft}")
        await self.click(20, "menu:parent:homework")
        delivered = self.bot.send_message.await_args.kwargs
        self.assertIn("Посмотрите разбор", delivered["text"])
        self.assertEqual([{"type": "video", "payload": {"token": "clip"}}], delivered["attachments"])

    async def test_debt_without_subscription_and_settlement(self):
        impulse = self.dp.workflow_data["impulse"]
        impulse.get_accounts_by_client.return_value = {}
        impulse.find_visits.return_value = []
        impulse.pick_active_account = ImpulseCRMClient.pick_active_account
        await self.click(10, f"att:{self.lesson}:200")
        self.assertEqual([], self.db.open_debts())
        self.assertIn("долг", self.bot.send_message.await_args.kwargs["text"])
        for _ in range(2):
            await self.click(10, f"debt:{self.lesson}:200")
        self.assertEqual(1, len(self.db.open_debts()))
        impulse.check_visit.assert_not_awaited()
        row = self.db.open_debts()[0]
        await self.click(30, f"settle:{row['id']}")
        self.assertFalse(self.db.open_debts())
        self.assertIn(200, self.db.debt_attendance(self.lesson))

    async def test_freeze_notice_and_reminders_are_per_student(self):
        from scheduler import ReminderScheduler
        lesson = self.cache.get_lesson.return_value
        lesson["time_from"] = "2030-05-01 12:00:00"
        lesson["status"] = 1
        with patch("bot.handlers.teacher.can_freeze", return_value=True):
            await self.click(10, f"tfrz_other:{self.lesson}:200")
            await self.click(10, f"tfrz_other:{self.lesson}:200")
        notices = [c.kwargs for c in self.bot.send_message.await_args_list if c.kwargs["user_id"] == 30]
        self.assertEqual(1, len(notices))
        self.assertNotIn("attachments", notices[0])
        self.assertFalse(self.db.get_freezes_awaiting_certificate())
        scheduler = object.__new__(ReminderScheduler)
        scheduler.db, scheduler.bot = self.db, self.bot
        scheduler.impulse, scheduler.cache = self.dp.workflow_data["impulse"], self.cache
        self.bot.send_message.reset_mock()
        await scheduler._notify_lesson(lesson, "1 час")
        recipients = [c.kwargs["user_id"] for c in self.bot.send_message.await_args_list]
        self.assertNotIn(20, recipients)
        self.assertIn(21, recipients)
        self.bot.send_message.reset_mock()
        with patch("scheduler.fetch_lessons", AsyncMock(return_value=[lesson])):
            await scheduler.send_daily_schedule()
        recipients = [c.kwargs["user_id"] for c in self.bot.send_message.await_args_list]
        self.assertNotIn(20, recipients)
        self.assertIn(21, recipients)

    async def test_teacher_can_reach_all_100_lessons_with_actions(self):
        self.dp.workflow_data["impulse"].find_visits.return_value = []
        self.cache.get_lessons.return_value = [
            dict(self.cache.get_lesson.return_value, id=f"{i:03}", time_from="2030-05-01 10:00")
            for i in reversed(range(100))
        ]
        payload = "schedule:month"
        seen = []
        for page in range(1, 21):
            self.bot.send_message.reset_mock()
            await self.click(10, payload)
            buttons = [button["payload"] for call in self.bot.send_message.await_args_list
                       for att in call.kwargs.get("attachments") or []
                       for row in att["payload"]["buttons"] for button in row]
            ids = [item[3:] for item in buttons if item.startswith("hw:")]
            self.assertEqual(len(ids), 5)
            for lid in ids:
                self.assertIn(f"att:{lid}:200", buttons)
                self.assertIn(f"transfer:{lid}", buttons)
            seen.extend(ids)
            self.assertEqual(self.bot.send_message.await_args.kwargs["text"], f"Страница {page} из 20")
            if page < 20:
                payload = next(b for b in buttons if b.startswith("teacher_page:") and b.endswith(f":{page+1}"))
        self.assertEqual(seen, [f"{i:03}" for i in range(100)])
        await self.click(10, "hw:099")
        self.assertIn("Кому", self.bot.send_message.await_args.kwargs["text"])
