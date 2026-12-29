import csv
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Q, Sum
from django.db.models.functions import Coalesce
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import AchievementForm, PeriodForm
from .models import Achievement, Group, User


# Ограничивает доступ к странице по ролям.
# Пример: @roles("curator") пускает только куратора.
def roles(*allowed):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role not in allowed:
                raise PermissionDenied
            return view(request, *args, **kwargs)
        return wrapper
    return decorator


# Кто видит данные студента: он сам, его куратор или администратор.
def can_see(user, student):
    if user == student or user.role == "admin":
        return True
    return bool(user.role == "curator" and student.group
                and student.group.curator_id == user.id)


# Главная (/): отправляет пользователя на страницу его роли.
@login_required
def home(request):
    return redirect({"student": "my_list", "curator": "queue"}.get(request.user.role, "rating"))


# Мои достижения (/my/): войти как student.
@roles("student")
def my_list(request):
    return redirect("portfolio", pk=request.user.pk)


# Портфолио (/portfolio/<номер>/): нажать на фамилию в рейтинге.
@login_required
def portfolio(request, pk):
    student = get_object_or_404(User, pk=pk, role="student")
    if not can_see(request.user, student):
        raise PermissionDenied
    items = student.achievements.select_related("category")
    own = request.user == student
    if not own:
        items = items.filter(status="approved")
    total = student.achievements.filter(status="approved").aggregate(s=Sum("points"))["s"] or 0
    return render(request, "portfolio.html",
                  {"student": student, "items": items, "total": total, "own": own})


# Добавить (/add/) или изменить (/edit/<номер>/): кнопки «Добавить» и «Изменить».
@roles("student")
def edit(request, pk=None):
    item = None
    if pk:
        item = get_object_or_404(Achievement, pk=pk, student=request.user,
                                 status__in=["pending", "rejected"])
    form = AchievementForm(request.POST or None, request.FILES or None, instance=item)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.student = request.user
        obj.status, obj.reviewer, obj.comment = "pending", None, ""
        obj.save()
        messages.success(request, "Отправлено на проверку.")
        return redirect("my_list")
    return render(request, "form.html", {"form": form})


# Удалить: кнопка «Удалить» у неподтверждённого достижения.
@roles("student")
@require_POST
def delete(request, pk):
    item = get_object_or_404(Achievement, pk=pk, student=request.user,
                             status__in=["pending", "rejected"])
    item.file.delete(save=False)
    item.delete()
    return redirect("my_list")


# Открыть файл: ссылка «Файл», права проверяются.
@login_required
def proof(request, pk):
    item = get_object_or_404(Achievement, pk=pk)
    if not can_see(request.user, item.student):
        raise PermissionDenied
    try:
        return FileResponse(item.file.open("rb"))
    except FileNotFoundError:
        raise Http404("Файл не найден")


# Очередь проверки (/queue/): войти как curator.
@roles("curator")
def queue(request):
    items = Achievement.objects.filter(
        status="pending", student__group__curator=request.user
    ).select_related("student", "student__group", "category")
    return render(request, "queue.html", {"items": items})


# Кнопки «Подтвердить» и «Отклонить». Балл = базовый балл * уровень.
# Для отклонения нужно написать комментарий.
@roles("curator")
@require_POST
def review(request, pk):
    item = get_object_or_404(Achievement, pk=pk, status="pending")
    if not can_see(request.user, item.student):
        raise PermissionDenied
    action = request.POST.get("action")
    comment = request.POST.get("comment", "").strip()
    if action == "approve":
        item.status, item.points = "approved", item.category.base_points * item.level
    elif action == "reject" and comment:
        item.status = "rejected"
    else:
        messages.error(request, "Для отклонения укажите причину.")
        return redirect("queue")
    item.reviewer, item.comment = request.user, comment
    item.save()
    return redirect("queue")


# Считает рейтинг по подтверждённым достижениям с учётом фильтров.
def get_rating(params):
    form = PeriodForm(params)
    form.is_valid()
    data = form.cleaned_data
    students = User.objects.filter(role="student").select_related("group")
    if data.get("group"):
        students = students.filter(group_id=data["group"])
    approved = Q(achievements__status="approved")
    if data.get("date_from"):
        approved &= Q(achievements__event_date__gte=data["date_from"])
    if data.get("date_to"):
        approved &= Q(achievements__event_date__lte=data["date_to"])
    return students.annotate(
        total=Coalesce(Sum("achievements__points", filter=approved), 0)
    ).order_by("-total", "full_name")


# Рейтинг (/rating/): войти как curator или admin.
@roles("curator", "admin")
def rating(request):
    students = get_rating(request.GET)
    if request.user.role == "curator":
        students = students.filter(group__curator=request.user)
    groups = Group.objects.all()
    if request.user.role == "curator":
        groups = groups.filter(curator=request.user)
    return render(request, "rating.html", {"students": students, "groups": groups})


def safe_cell(value):
    """Защита от формул в Excel."""
    text = str(value)
    return "'" + text if text.startswith(("=", "+", "-", "@")) else text


# Выгрузка: ссылка «Скачать CSV» на странице рейтинга.
@roles("curator", "admin")
def export_csv(request):
    students = get_rating(request.GET)
    if request.user.role == "curator":
        students = students.filter(group__curator=request.user)
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="rating.csv"'
    response.write("\ufeff")
    writer = csv.writer(response, delimiter=";")
    writer.writerow(["Место", "ФИО", "Группа", "Баллы"])
    for place, s in enumerate(students, start=1):
        writer.writerow([place, safe_cell(s), safe_cell(s.group or ""), s.total])
    return response
