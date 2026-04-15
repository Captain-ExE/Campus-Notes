from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.db.models import Q
from notes.models import NotePost
from django.db.models import Sum


def home(request):
    return render(request, "home.html")



User = get_user_model()

@login_required
def admin_profile(request):
    if not request.user.is_staff:
        return HttpResponseForbidden("Not authorized")

    # --- Stats ---
    total_users = User.objects.count()
    total_teachers = User.objects.filter(role="teacher").count()
    total_pdfs = NotePost.objects.count()
    pdfs = NotePost.objects.select_related("author").order_by("-created_at")[:50]

    # --- Filters ---
    q = request.GET.get("q", "").strip()
    role = request.GET.get("role", "").strip()

    users = User.objects.all().order_by("-date_joined")

    if q:
        users = users.filter(
            Q(email__icontains=q) |
            Q(username__icontains=q) |
            Q(first_name__icontains=q) |
            Q(last_name__icontains=q)
        )

    if role:
        users = users.filter(role=role)

    pdfs = []  # will be updated after Notes module

    return render(request, "core/admin_profile.html", {
        "total_users": total_users,
        "total_teachers": total_teachers,
        "total_pdfs": total_pdfs,
        "users": users,
        "pdfs": pdfs,
        "q": q,
        "role": role,
    })

@require_POST
@login_required
def admin_make_teacher(request, user_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("Not authorized")

    u = get_object_or_404(User, id=user_id)

    # Safety: don't change other staff/superusers if you want strict rules
    if u.is_superuser:
        messages.error(request, "You cannot change role of a superuser.")
        return redirect("admin_profile")

    u.role = "teacher"
    u.save(update_fields=["role"])
    messages.success(request, f"{u.email} is now a Teacher.")
    return redirect("admin_profile")


@require_POST
@login_required
def admin_make_student(request, user_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("Not authorized")

    u = get_object_or_404(User, id=user_id)

    if u.is_superuser:
        messages.error(request, "You cannot change role of a superuser.")
        return redirect("admin_profile")

    u.role = "student"
    u.save(update_fields=["role"])
    messages.success(request, f"{u.email} is now a Student.")
    return redirect("admin_profile")


@require_POST
@login_required
def admin_delete_user(request, user_id):
    if not request.user.is_staff:
        return HttpResponseForbidden("Not authorized")

    u = get_object_or_404(User, id=user_id)

    # Safety: admin cannot delete themselves
    if u.id == request.user.id:
        messages.error(request, "You cannot delete your own account.")
        return redirect("admin_profile")

    # Safety: don't delete superusers here
    if u.is_superuser:
        messages.error(request, "You cannot delete a superuser.")
        return redirect("admin_profile")

    email = u.email
    u.delete()
    messages.success(request, f"User deleted: {email}")
    return redirect("admin_profile")



#user profile view
@login_required
def profile(request):
    user = request.user

    # Admin/staff should use the admin dashboard
    if user.is_staff:
        return redirect("admin_profile")

    # My notes queryset
    my_notes = NotePost.objects.filter(author=user).order_by("-created_at")

    # Stats (safe even if no notes)
    stats = {
        "my_uploads": my_notes.count(),
        "my_views": my_notes.aggregate(total=Sum("views_count"))["total"] or 0,
        "my_downloads": my_notes.aggregate(total=Sum("downloads_count"))["total"] or 0,
    }

    return render(request, "core/profile.html", {
        "stats": stats,
        "my_notes": my_notes,
    })

#notes
def home(request):
    qs = NotePost.objects.select_related("author")

    # ---- Query params ----
    q = request.GET.get("q", "").strip()
    department = request.GET.get("department", "").strip()
    course = request.GET.get("course", "").strip()
    semester = request.GET.get("semester", "").strip()
    sort = request.GET.get("sort", "newest").strip()

    # ---- Search ----
    if q:
        qs = qs.filter(
            Q(title__icontains=q) |
            Q(description__icontains=q) |
            Q(course__icontains=q) |
            Q(department__icontains=q)
        )

    # ---- Filters ----
    if department:
        qs = qs.filter(department__icontains=department)
    if course:
        qs = qs.filter(course__icontains=course)
    if semester:
        qs = qs.filter(semester__icontains=semester)

    # ---- Most Downloaded (top 6, independent of filters) ----
    most_downloaded = (
        NotePost.objects
        .select_related("author")
        .order_by("-downloads_count", "-created_at")[:6]
    )

    # ---- Sorting for recent ----
    if sort == "downloads":
        recent_notes = qs.order_by("-downloads_count", "-created_at")
    else:
        recent_notes = qs.order_by("-created_at")

    recent_notes = recent_notes[:30]

    return render(request, "home.html", {
        "most_downloaded": most_downloaded,
        "notes": recent_notes,
        "q": q,
        "department": department,
        "course": course,
        "semester": semester,
        "sort": sort,
    })