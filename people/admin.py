
from django.contrib import admin
from django import forms
from .models import Student


class StudentAdminForm(forms.ModelForm):
    pin = forms.CharField(
        max_length=4,
        min_length=4,
        required=False,
        widget=forms.PasswordInput,
        help_text="Enter a 4-digit PIN. Leave blank to keep the existing PIN.",
    )

    class Meta:
        model = Student
        fields = "__all__"
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.existing_pin = self.instance.pin

    def clean_pin(self):
        pin = self.cleaned_data.get("pin")

        if pin and (not pin.isdigit() or len(pin) != 4):
            raise forms.ValidationError(
                "PIN must contain exactly 4 digits."
            )

        return pin

    def save(self, commit=True):
        student = super().save(commit=False)
        raw_pin = self.cleaned_data.get("pin")

        if raw_pin:
            student.set_pin(raw_pin)
        else:
            student.pin = self.existing_pin

        if commit:
            student.save()
            self.save_m2m()

        return student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    form = StudentAdminForm

    list_display = (
        "learner_reference",
        "first_name",
        "surname",
        "is_active",
    )

    search_fields = (
        "learner_reference",
        "first_name",
        "surname",
    )

    list_filter = ("is_active",)

    readonly_fields = ("learner_reference", "created_at", "updated_at")
