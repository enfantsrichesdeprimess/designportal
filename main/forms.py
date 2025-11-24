from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
import re
from .models import Application, Category


class UserRegisterForm(UserCreationForm):
    last_name = forms.CharField(max_length=100, label='Фамилия',
                                widget=forms.TextInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(max_length=100, label='Имя', widget=forms.TextInput(attrs={'class': 'form-control'}))
    patronymic = forms.CharField(max_length=100, label='Отчество', required=False,
                                 widget=forms.TextInput(attrs={'class': 'form-control'}))
    username = forms.CharField(label='Логин', widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control'}))
    password1 = forms.CharField(label='Пароль', widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    password2 = forms.CharField(label='Подтверждение пароля',
                                widget=forms.PasswordInput(attrs={'class': 'form-control'}))
    agree = forms.BooleanField(label='Согласие на обработку персональных данных')

    class Meta:
        model = User
        fields = ['last_name', 'first_name', 'patronymic', 'username', 'email', 'password1', 'password2', 'agree']

    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')
        if not re.match(r'^[а-яА-ЯёЁ\s\-]+$', last_name):
            raise forms.ValidationError("Фамилия должна содержать только буквы кириллицы, дефис и пробелы")
        return last_name

    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')
        if not re.match(r'^[а-яА-ЯёЁ\s\-]+$', first_name):
            raise forms.ValidationError("Имя должно содержать только буквы кириллицы, дефис и пробелы")
        return first_name

    def clean_patronymic(self):
        patronymic = self.cleaned_data.get('patronymic')
        if patronymic and not re.match(r'^[а-яА-ЯёЁ\s\-]+$', patronymic):
            raise forms.ValidationError("Отчество должно содержать только буквы кириллицы, дефис и пробелы")
        return patronymic

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if not re.match(r'^[a-zA-Z\-]+$', username):
            raise forms.ValidationError("Логин должен содержать только латиницу и дефис")
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Этот логин уже занят")
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Этот email уже используется")
        return email

    def clean_agree(self):
        agree = self.cleaned_data.get('agree')
        if not agree:
            raise forms.ValidationError("Необходимо согласие на обработку персональных данных")
        return agree

    def save(self, commit=True):
        user = super().save(commit=False)
        user.last_name = self.cleaned_data['last_name']
        user.first_name = self.cleaned_data['first_name']
        if commit:
            user.save()
        return user


class UserLoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['title', 'description', 'category', 'image']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'category': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image:
            if image.size > 2 * 1024 * 1024:  # 2MB
                raise forms.ValidationError("Размер изображения не должен превышать 2 МБ")
            ext = image.name.split('.')[-1].lower()
            if ext not in ['jpg', 'jpeg', 'png', 'bmp']:
                raise forms.ValidationError("Допустимые форматы: jpg, jpeg, png, bmp")
        return image


class ApplicationStatusForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['status', 'admin_comment', 'design_image']
        widgets = {
            'admin_comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        admin_comment = cleaned_data.get('admin_comment')
        design_image = cleaned_data.get('design_image')

        if status == 'in_progress' and not admin_comment:
            raise forms.ValidationError("При принятии в работу необходимо указать комментарий")

        if status == 'completed' and not design_image:
            raise forms.ValidationError("При завершении заявки необходимо прикрепить готовый дизайн")

        return cleaned_data


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
        }