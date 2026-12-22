"""
URL configuration for akta project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from aktaapp.views import ForgotPassword, PasswordChange, PasswordReset, SuccessView, indexview , login_view, user_registration
from aktaapp import admin_urls,user_urls,conviner_urls, secretary_urls


urlpatterns = [
    path('admin/', admin_urls.urls()),
    path('user/',user_urls.urls()),
    path('conviner/',conviner_urls.urls()),
    path('secretary/',secretary_urls.urls()),
    path('',indexview.as_view()),
    path('login',login_view.as_view()),
    path('userregistration',user_registration.as_view()),
    path('forgot-password/', ForgotPassword.as_view(), name='forgot_password'),
    path('password-reset/<uidb64>/<token>/',PasswordReset.as_view(), name='password_reset'),
    path('password-change/', PasswordChange.as_view(), name='password_change'),
    path('success/', SuccessView.as_view(), name='success'),

]
if settings.DEBUG:
    urlpatterns+=static(settings.STATIC_URL,document_root=settings.STATIC_ROOT)
    urlpatterns+=static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)