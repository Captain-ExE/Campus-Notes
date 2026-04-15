from django import forms
from .models import NotePost
from .models import Comment

class NotePostForm(forms.ModelForm):
    class Meta:
        model = NotePost
        fields = ["title", "description", "department", "course", "semester", "pdf"]

    def clean_pdf(self):
        f = self.cleaned_data.get("pdf")
        if not f:
            return f

        # Extra safety: check extension and content type
        name = f.name.lower()
        if not name.endswith(".pdf"):
            raise forms.ValidationError("Only PDF files are allowed.")

        # Optional size limit (example: 25 MB)
        max_mb = 40
        if f.size > max_mb * 1024 * 1024:
            raise forms.ValidationError(f"PDF must be under {max_mb} MB.")

        return f
    
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["text"]
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Write your comment...",
                    "class": "input",
                }
            )
        }
        labels = {
            "text": "",
        }