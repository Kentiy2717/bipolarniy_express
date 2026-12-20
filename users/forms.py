from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import MyUser


class MyUserCreationForm(UserCreationForm):
    """Форма регистрации с кастомной моделью"""
    
    class Meta:
        model = MyUser
        fields = ('username', 'email', 'password1', 'password2')


class MyUserChangeForm(UserChangeForm):
    """Форма изменения данных пользователя"""
    
    class Meta:
        model = MyUser
        fields = ('first_name', 'last_name', 'email', 'avatar', 'bio')
