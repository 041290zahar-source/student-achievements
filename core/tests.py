import shutil
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Achievement, Category, Group, User

MEDIA = tempfile.mkdtemp()


# Запуск тестов: python manage.py test
@override_settings(MEDIA_ROOT=MEDIA)
class AchievementTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA, ignore_errors=True)

    def setUp(self):
        self.curator = User.objects.create_user("c", password="x", role="curator")
        self.other = User.objects.create_user("c2", password="x", role="curator")
        group = Group.objects.create(name="G", curator=self.curator)
        self.student = User.objects.create_user("s", password="x", group=group)
        self.category = Category.objects.create(name="Олимпиада", type="study", base_points=10)

    def make(self):
        return Achievement.objects.create(student=self.student, category=self.category,
            title="Тест", level=3, event_date="2026-01-10",
            file=SimpleUploadedFile("a.pdf", b"%PDF-1.4"))

    def test_approve_gives_points(self):
        item = self.make()
        self.client.force_login(self.curator)
        self.client.post(reverse("review", args=[item.pk]), {"action": "approve"})
        item.refresh_from_db()
        self.assertEqual((item.status, item.points), ("approved", 30))

    def test_foreign_curator_forbidden(self):
        item = self.make()
        self.client.force_login(self.other)
        response = self.client.post(reverse("review", args=[item.pk]), {"action": "approve"})
        self.assertEqual(response.status_code, 403)

    def test_bad_file_rejected(self):
        self.client.force_login(self.student)
        self.client.post(reverse("add"), {"title": "T", "category": self.category.pk,
            "level": 1, "event_date": "2026-01-10",
            "file": SimpleUploadedFile("a.exe", b"MZ")})
        self.assertEqual(Achievement.objects.count(), 0)

    def test_pages_open(self):
        self.make()
        for user, names in [(self.student, ["add"]), (self.curator, ["queue", "rating", "export_csv"])]:
            self.client.force_login(user)
            for name in names:
                self.assertEqual(self.client.get(reverse(name)).status_code, 200, name)
        self.client.force_login(self.student)
        self.assertEqual(self.client.get(reverse("portfolio", args=[self.student.pk])).status_code, 200)
