import uuid
from typing import ClassVar

from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    submission_id = forms.UUIDField(widget=forms.HiddenInput, initial=uuid.uuid4, required=False)
    message = forms.CharField(max_length=5000, widget=forms.Textarea(attrs={"rows": 5}))

    class Meta:
        model = ContactMessage
        fields = ("name", "email", "subject", "message")
        widgets: ClassVar = {
            "name": forms.TextInput(attrs={"autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
        }

    def clean_submission_id(self):
        # Old forms opened before an upgrade may have no ID.
        return self.cleaned_data.get("submission_id") or uuid.uuid4()
