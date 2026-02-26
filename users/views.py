import uuid
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView
from django.urls import reverse_lazy
from django.views.generic import CreateView, FormView, TemplateView
from django.core.mail import send_mail
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from django.template.loader import render_to_string
from .forms import CustomUserCreationForm, CustomAuthenticationForm
from .models import CustomUser

# Create your views here.

class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('email_confirmation_sent')

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False
        user.confirmation_token = str(uuid.uuid4())
        user.save()

        # Отправка письма подтверждения
        subject = 'Подтверждение email'
        message = render_to_string('users/email_confirmation.txt', {
            'user': user,
            'token': user.confirmation_token,
        })
        send_mail(subject, message, 'noreply@yoursite.com', [user.email])

        messages.success(self.request, 'Регистрация успешна! Проверьте email для подтверждения.')
        return super().form_valid(form)

def confirm_email(request, token):
    try:
        user = CustomUser.objects.get(confirmation_token=token)
        user.is_active = True
        user.is_email_confirmed = True
        user.confirmation_token = None
        user.save()
        messages.success(request, 'Email подтверждён! Теперь вы можете войти.')
        return redirect('login')
    except CustomUser.DoesNotExist:
        messages.error(request, 'Неверная ссылка подтверждения.')
        return redirect('home')

class LoginView(FormView):
    template_name = 'users/login.html'
    form_class = CustomAuthenticationForm
    success_url = reverse_lazy('dashboard')

    def form_valid(self, form):
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        user = authenticate(email=email, password=password)

        if user is not None:
            if user.is_active:
                login(self.request, user)
                return redirect(self.get_success_url())
            else:
                messages.error(self.request, 'Аккаунт не активен. Подтвердите email.')
        else:
            messages.error(self.request, 'Неверный email или пароль.')
        return self.form_invalid(form)

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('home')

class EmailConfirmationSentView(TemplateView):
    template_name = 'users/email_confirmation_sent.html'