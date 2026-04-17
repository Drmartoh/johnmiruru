from django import forms

from .models import ContactMessage, Donation, RSVP, Supporter, Volunteer


BASE_INPUT_CLASS = (
    "mt-1 w-full rounded-xl border border-white/15 bg-black/20 px-4 py-3 "
    "text-white placeholder:text-white/40 outline-none focus:ring-2 focus:ring-campaign-gold/50 "
    "focus:border-white/30 transition"
)


def _apply_tailwind(form: forms.Form):
    for field in form.fields.values():
        widget = field.widget
        existing = widget.attrs.get("class", "")
        widget.attrs["class"] = f"{existing} {BASE_INPUT_CLASS}".strip()


class SupporterForm(forms.ModelForm):
    class Meta:
        model = Supporter
        fields = ["full_name", "phone", "location", "interest"]
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "location": forms.TextInput(attrs={"placeholder": "e.g. Ruthimitu, Gachui, Kihumbu-ini…"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_tailwind(self)


class VolunteerForm(forms.ModelForm):
    class Meta:
        model = Volunteer
        fields = ["full_name", "phone", "location", "skills", "availability", "notes"]
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "location": forms.TextInput(attrs={"placeholder": "Your area in/near the ward"}),
            "skills": forms.TextInput(attrs={"placeholder": "Mobilization, youth outreach, social media…"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Anything else we should know?"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_tailwind(self)


class RSVPForm(forms.ModelForm):
    class Meta:
        model = RSVP
        fields = ["full_name", "phone", "email", "guests", "message"]
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "message": forms.TextInput(attrs={"placeholder": "Optional message"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_tailwind(self)


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["full_name", "phone", "email", "subject", "message"]
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email"}),
            "subject": forms.TextInput(attrs={"placeholder": "How can we help?"}),
            "message": forms.Textarea(attrs={"rows": 5, "placeholder": "Write your message here…"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_tailwind(self)


class DonationPledgeForm(forms.ModelForm):
    """
    Optional: captures a pledge/simulated STK push request.
    This does NOT initiate real M-Pesa payments.
    """

    class Meta:
        model = Donation
        fields = ["full_name", "phone", "amount"]
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "e.g. 07xx xxx xxx"}),
            "amount": forms.NumberInput(attrs={"min": 10, "step": 10, "placeholder": "KES"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _apply_tailwind(self)

