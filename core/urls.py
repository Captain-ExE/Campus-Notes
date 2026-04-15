from django.urls import path
from . import views

urlpatterns = [
    path("admin-profile/", views.admin_profile, name="admin_profile"),

    # Admin dashboard actions (POST) — DO NOT start with /admin/
    path("dashboard/users/<int:user_id>/make-teacher/", views.admin_make_teacher, name="admin_make_teacher"),
    path("dashboard/users/<int:user_id>/make-student/", views.admin_make_student, name="admin_make_student"),
    path("dashboard/users/<int:user_id>/delete/", views.admin_delete_user, name="admin_delete_user"),

    path("profile/", views.profile, name="profile"),
]

