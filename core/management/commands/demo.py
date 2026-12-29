from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from core.models import Category, Group, User


# Запуск: python manage.py demo
class Command(BaseCommand):
    help = "Создаёт демонстрационные данные (только для разработки)"

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Команда доступна только при DEBUG.")

        def user(login, **fields):
            obj, created = User.objects.get_or_create(username=login, defaults=fields)
            if created:
                obj.set_password("demo12345")
                obj.save()
            return obj

        curator = user("curator", role="curator", full_name="Петрова Анна Сергеевна")
        group, _ = Group.objects.get_or_create(name="ИС-31", defaults={"curator": curator})
        user("student", full_name="Иванов Иван Иванович", group=group)
        user("admin", full_name="Администратор", is_staff=True, is_superuser=True)
        for name, kind, points in [("Олимпиада", "study", 10), ("Научная публикация", "study", 15),
                                   ("Спорт", "extra", 8), ("Волонтёрство", "extra", 5)]:
            Category.objects.get_or_create(name=name, defaults={"type": kind, "base_points": points})
        self.stdout.write("Готово: student, curator, admin. Пароль demo12345")
