"""Validation for customer-provided checkout contact details."""

from django import forms
from django.contrib.auth.forms import UserCreationForm 
from django.contrib.auth.models import User

class CheckoutContactForm(forms.Form):
    """Contact data copied onto the order before the customer leaves for Stripe."""

    first_name = forms.CharField(max_length=150, strip=True)
    last_name = forms.CharField(max_length=150, strip=True)
    email = forms.EmailField(max_length=254)
    phone = forms.CharField(max_length=32, strip=True)


class LoginForm(forms.Form):
    email = forms.EmailField(max_length=254)
    password = forms.CharField(widget=forms.PasswordInput, strip=True)

class NewUserForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super(NewUserForm, self).save(commit=False)
        user.email = self.cleaned_data['email']
        if commit:
            user.save()
        return user
    
    def clean_email(self):
       email = self.cleaned_data.get('email')
       try:
           match = User.objects.get(email=email)
       except User.DoesNotExist:
           return email
       raise forms.ValidationError("L'adresse email est déjà enregistrée.")


class UpdateUserForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data.get("email")

        if User.objects.filter(email=email).exclude(
            pk=self.instance.pk
        ).exists():
            raise forms.ValidationError(
                "Cette adresse email est déjà utilisée."
            )

        return email


class ContactForm(forms.Form):
    name = forms.CharField(
        max_length=100,
        label="Nom",
        widget=forms.TextInput(attrs={
            'placeholder': 'Votre nom',
            'class': 'w-full rounded-sm border border-white/15 bg-white/10 px-4 py-3 text-sm text-white placeholder-gray-400 focus:border-brand focus:outline-none',
        })
    )

    email = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            'placeholder': 'Votre adresse email',
            'class': 'w-full rounded-sm border border-white/15 bg-white/10 px-4 py-3 text-sm text-white placeholder-gray-400 focus:border-brand focus:outline-none',
        })
    )

    subject = forms.CharField(
        max_length=200,
        label="Sujet",
        widget=forms.TextInput(attrs={
            'placeholder': 'Sujet de votre demande',
            'class': 'w-full rounded-sm border border-white/15 bg-white/10 px-4 py-3 text-sm text-white placeholder-gray-400 focus:border-brand focus:outline-none',
        })
    )

    message = forms.CharField(
        label="Message",
        widget=forms.Textarea(attrs={
            'placeholder': 'Écrivez votre message ici...',
            'rows': 5,
            'class': 'w-full resize-y rounded-sm border border-white/15 bg-white/10 px-4 py-3 text-sm text-white placeholder-gray-400 focus:border-brand focus:outline-none',
        })
    )