from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models


class NotePost(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notes",
    )

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    # Keep these as simple text for now (we can normalize later into models)
    department = models.CharField(max_length=100)
    course = models.CharField(max_length=100)
    semester = models.CharField(max_length=50)

    pdf = models.FileField(
        upload_to="notes_pdfs/",
        validators=[FileExtensionValidator(["pdf"])],
    )

    views_count = models.PositiveIntegerField(default=0)
    downloads_count = models.PositiveIntegerField(default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name="verified_notes"
    )
    verified_at = models.DateTimeField(null=True, blank=True)

class Comment(models.Model):
    note = models.ForeignKey(
        NotePost,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Comment by {self.user} on {self.note.title}"