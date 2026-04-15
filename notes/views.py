from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import F
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from .forms import NotePostForm
from .models import NotePost, Comment
from django.utils import timezone
from .forms import CommentForm



def note_list(request):
    qs = NotePost.objects.select_related("author").order_by("-created_at")
    return render(request, "notes/note_list.html", {"notes": qs})


def note_detail(request, pk):
    note = get_object_or_404(NotePost.objects.select_related("author"), pk=pk)
    comments = note.comments.select_related("user").order_by("-created_at")

    if request.method == "POST":
        if request.user.is_authenticated:
            form = CommentForm(request.POST)
            if form.is_valid():
                new_comment = form.save(commit=False)
                new_comment.note = note
                new_comment.user = request.user
                new_comment.save()
                return redirect("notes:detail", pk=note.pk)  # ensures page reloads with new comment
        else:
            return redirect("login")
    else:
        form = CommentForm()

    return render(request, "notes/note_detail.html", {
        "note": note,
        "comments": comments,
        "form": form
    })

def note_download(request, pk):
    note = get_object_or_404(NotePost, pk=pk)
    if not note.pdf:
        raise Http404("File not found")

    NotePost.objects.filter(pk=pk).update(downloads_count=F("downloads_count") + 1)

    # Force download
    return FileResponse(note.pdf.open("rb"), as_attachment=True, filename=note.pdf.name.split("/")[-1])


@login_required
def note_create(request):
    if request.method == "POST":
        form = NotePostForm(request.POST, request.FILES)
        if form.is_valid():
            note = form.save(commit=False)
            note.author = request.user
            note.save()
            messages.success(request, "PDF uploaded successfully.")
            return redirect("notes:detail", pk=note.pk)
    else:
        form = NotePostForm()

    return render(request, "notes/note_form.html", {"form": form, "mode": "create"})


@login_required
def note_update(request, pk):
    note = get_object_or_404(NotePost, pk=pk)

    # Owner OR staff can edit
    if not (request.user.is_staff or note.author_id == request.user.id):
        return redirect("notes:detail", pk=pk)

    if request.method == "POST":
        form = NotePostForm(request.POST, request.FILES, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, "Note updated.")
            return redirect("notes:detail", pk=pk)
    else:
        form = NotePostForm(instance=note)

    return render(request, "notes/note_form.html", {"form": form, "mode": "edit", "note": note})


@login_required
def note_delete(request, pk):
    note = get_object_or_404(NotePost, pk=pk)

    # Owner OR staff can delete
    if not (request.user.is_staff or note.author_id == request.user.id):
        return redirect("notes:detail", pk=pk)

    if request.method == "POST":
        note.delete()
        messages.success(request, "Note deleted.")
        return redirect("notes:list")

    return render(request, "notes/note_confirm_delete.html", {"note": note})


@login_required
def note_verify(request, pk):
    note = get_object_or_404(NotePost, pk=pk)

    # Only teacher or staff can verify
    if not (request.user.is_staff or getattr(request.user, "role", "") == "teacher"):
        return HttpResponseForbidden("Not authorized")

    if not note.is_verified:
        note.is_verified = True
        note.verified_by = request.user
        note.verified_at = timezone.now()
        note.save(update_fields=["is_verified", "verified_by", "verified_at"])
        messages.success(request, "Marked as Verified.")
    return redirect("notes:detail", pk=pk)


@login_required
def note_unverify(request, pk):
    note = get_object_or_404(NotePost, pk=pk)

    # Only staff can unverify (optional rule)
    if not request.user.is_staff:
        return HttpResponseForbidden("Not authorized")

    note.is_verified = False
    note.verified_by = None
    note.verified_at = None
    note.save(update_fields=["is_verified", "verified_by", "verified_at"])
    messages.success(request, "Verification removed.")
    return redirect("notes:detail", pk=pk)