from django.urls import path
from . import views

app_name = "notes"

urlpatterns = [
    path("", views.note_list, name="list"),
    path("upload/", views.note_create, name="create"),
    path("<int:pk>/", views.note_detail, name="detail"),
    path("<int:pk>/download/", views.note_download, name="download"),
    path("<int:pk>/edit/", views.note_update, name="edit"),
    path("<int:pk>/delete/", views.note_delete, name="delete"),
    path("<int:pk>/verify/", views.note_verify, name="verify"),
    path("<int:pk>/unverify/", views.note_unverify, name="unverify"),

]
