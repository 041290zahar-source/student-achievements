from pathlib import Path

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


# Учебная группа. Создаётся в админке: /admin/ → Группы.
class Group(models.Model):
    name = models.CharField("Название", max_length=30, unique=True)
    curator = models.ForeignKey("User", verbose_name="Куратор", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="curated_groups",
        limit_choices_to={"role": "curator"})

    class Meta:
        verbose_name, verbose_name_plural = "Группа", "Группы"

    def __str__(self):
        return self.name


# Пользователь. Создаётся в админке: /admin/ → Пользователи.
class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student", "Студент"
        CURATOR = "curator", "Куратор"
        ADMIN = "admin", "Администратор"

    full_name = models.CharField("ФИО", max_length=150, blank=True)
    role = models.CharField("Роль", max_length=7, choices=Role.choices, default=Role.STUDENT)
    group = models.ForeignKey(Group, verbose_name="Учебная группа", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="students")

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.role = self.Role.ADMIN
        super().save(*args, **kwargs)

    def __str__(self):
        return self.full_name or self.username


# Категория и базовый балл. Изменяются в админке: /admin/ → Категории.
class Category(models.Model):
    class Type(models.TextChoices):
        STUDY = "study", "Учебное"
        EXTRA = "extra", "Внеучебное"

    name = models.CharField("Название", max_length=100, unique=True)
    type = models.CharField("Тип", max_length=5, choices=Type.choices)
    base_points = models.PositiveIntegerField("Базовый балл")

    class Meta:
        verbose_name, verbose_name_plural = "Категория", "Категории"

    def __str__(self):
        return f"{self.name} ({self.get_type_display().lower()})"


# Чтобы разрешить другой тип файла, добавьте его в signatures.
def validate_proof(file):
    """Проверяет расширение, размер и сигнатуру файла."""
    signatures = {".pdf": b"%PDF", ".jpg": b"\xff\xd8\xff",
                  ".jpeg": b"\xff\xd8\xff", ".png": b"\x89PNG"}
    signature = signatures.get(Path(file.name).suffix.lower())
    if not signature:
        raise ValidationError("Допустимы только PDF, JPG и PNG.")
    if file.size > 5 * 1024 * 1024:
        raise ValidationError("Файл больше 5 МБ.")
    file.seek(0)
    head = file.read(len(signature))
    file.seek(0)
    if head != signature:
        raise ValidationError("Содержимое файла не соответствует расширению.")


# Заявка студента. После изменения полей выполните:
# python manage.py makemigrations core
# python manage.py migrate
class Achievement(models.Model):
    class Level(models.IntegerChoices):
        COLLEGE = 1, "Внутри организации"
        CITY = 2, "Городской"
        REGION = 3, "Региональный"
        RUSSIA = 4, "Всероссийский"

    class Status(models.TextChoices):
        PENDING = "pending", "На проверке"
        APPROVED = "approved", "Подтверждено"
        REJECTED = "rejected", "Отклонено"

    student = models.ForeignKey(User, verbose_name="Студент",
        on_delete=models.CASCADE, related_name="achievements")
    category = models.ForeignKey(Category, verbose_name="Категория", on_delete=models.PROTECT)
    title = models.CharField("Название", max_length=200)
    level = models.IntegerField("Уровень", choices=Level.choices)
    event_date = models.DateField("Дата мероприятия")
    description = models.TextField("Описание", blank=True)
    file = models.FileField("Подтверждение", upload_to="proofs/%Y/", validators=[validate_proof])
    status = models.CharField("Статус", max_length=8, choices=Status.choices, default=Status.PENDING)
    points = models.PositiveIntegerField("Баллы", default=0)
    reviewer = models.ForeignKey(User, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="reviews")
    comment = models.TextField("Комментарий", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name, verbose_name_plural = "Достижение", "Достижения"
        ordering = ["-event_date", "-id"]

    def __str__(self):
        return self.title
