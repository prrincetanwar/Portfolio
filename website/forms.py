from django import forms

from .models import ContactMessage


class ContactForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.required = True
            existing_classes = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f"{existing_classes} contact-input".strip()
            field.widget.attrs['aria-required'] = 'true'
            field.widget.attrs['aria-label'] = field.label

    def _clean_text_required(self, field_name):
        value = (self.cleaned_data.get(field_name) or '').strip()
        if not value:
            raise forms.ValidationError(f'{self.fields[field_name].label} is required.')
        return value

    def clean_name(self):
        return self._clean_text_required('name')

    def clean_subject(self):
        return self._clean_text_required('subject')

    def clean_message(self):
        return self._clean_text_required('message')

    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Your Email'}),
            'subject': forms.TextInput(attrs={'class': 'form-control form-control-lg', 'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'class': 'form-control form-control-lg', 'rows': 5, 'placeholder': 'Tell me about your project or opportunity'}),
        }