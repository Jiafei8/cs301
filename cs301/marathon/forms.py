from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm, UserCreationForm
from .models import MarathonUser, Marathon
from django import forms

# form options
MARATHON_CHOICES = [
    ('5k','5K'),
    ('10k','10K'),
    ('half','Half'),
    ('full','Full'),
]

# widgets
class DateInput(forms.DateInput):
    input_type = 'date'

class CheckBoxInput(forms.CheckboxInput):
    input_type = 'checkbox'

class DurationInput(forms.TextInput):
    input_type = 'duration'

# forms
class MarathonUserCreationForm(AdminUserCreationForm):
    class Meta:
        model = MarathonUser
        fields = ("username", "email")

class MarathonUserChangeForm(UserChangeForm):
    class Meta:
        model = MarathonUser
        fields = ("username", "email")

class SignUpForm(UserCreationForm):
    class Meta:
        model = MarathonUser
        fields = ("username", "email")

    def __init__(self, *args, **kwargs):
        super(SignUpForm, self).__init__(*args, **kwargs)
        for field in ['username', 'password1', 'password2']:
            self.fields[field].help_text = None

class MarathonCreateForm(forms.Form):
    marathon_type = forms.ChoiceField(label="Marathon Type", choices=MARATHON_CHOICES)
    marathon_date = forms.DateField(label="Marathon Date", widget=DateInput)

class SplitCreateForm(forms.Form):
    distance = forms.FloatField(label="Split Distance (km)")
    duration = forms.DurationField(label="Split Duration (hh:mm:ss)", widget=DurationInput)

class SplitDeleteForm(forms.Form):
    pass