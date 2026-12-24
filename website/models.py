from typing import ClassVar

from django.db import models


class ContactMessage(models.Model):
    # Nullable so the additive migration leaves all previous messages intact.
    submission_id = models.UUIDField(null=True, unique=True, editable=False)
    name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=180)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering: ClassVar = ["-created_at"]

    def __str__(self):
        return f"Contact message #{self.pk}" if self.pk else "New contact message"
