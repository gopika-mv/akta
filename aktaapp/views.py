from django.shortcuts import render
from django.views.generic import TemplateView
from django.contrib.auth.models import User
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth import login, authenticate
from django.shortcuts import render,redirect
from django.contrib.auth import authenticate, login, update_session_auth_hash
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from aktaapp.models import *
from django.urls import reverse
# Create your views here.
class indexview(TemplateView):
    template_name="index.html"
    
class login_view(TemplateView):
    template_name="login.html"
    def post(self,request,*args,**kwargs):
        username=request.POST['username']
        print(username)
        password =request.POST['password']
        user=authenticate(username=username,password=password)
        if user is not  None:
            login(request,user)
            if user.last_name=='1':
                if user.is_superuser:
                    return redirect('/admin')
                elif UserType.objects.get(user_id=user.id).type=="secretary":
                   return redirect('/secretary')
                elif UserType.objects.get(user_id=user.id).type == "conviner":
                   return redirect('/conviner')
                elif UserType.objects.get(user_id=user.id).type == "user":
                   return redirect('/user')
                else:
                    return render(request,'login.html',{'message':" User Account Not Authenticated"})

            else:
                return render(request,'login.html',{'message':" User Account Not Authenticated"})
        else:
            return render(request,'index.html',{'message':"Invalid Username or Password"})


class user_registration(TemplateView):
    template_name = 'registration.html'
    def post(self, request, *args, **kwargs):
        fullname = request.POST['name']
        username = request.POST['username']
        address = request.POST['address']
        District = request.POST['District']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST['password']
        try:
            user = User.objects.create_user(username=username, password=password, first_name=fullname, email=email,last_name='0')
            user.save()
            reg = Tailor()
            reg.user = user
            reg.District = District
            reg.address = address
            reg.name=fullname
            reg.mobile = phone
            reg.status = 'applied'
            reg.save()
            usertype = UserType()
            usertype.user = user
            usertype.type = 'user'
            usertype.save()
            messages = "Register Successfully."
            return render(request, 'index.html', {'message': messages})
        except:
            messages = "Username already used!.."
            return render(request, 'index.html', {'message': messages})
        
class ForgotPassword(TemplateView):
    template_name = 'forgot_password.html'

    def post(self, request, *args, **kwargs):
        email = request.POST['email']
        try:
            user = User.objects.get(email=email)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)
            protocol = 'http'
            domain = request.META['HTTP_HOST']
            reset_url = reverse('password_reset', kwargs={'uidb64': uid, 'token': token})
            reset_url = f"{protocol}://{domain}{reset_url}"
            context = {
                'user': user,
                'protocol': protocol,
                'domain': domain,
                'uid': uid,
                'token': token,
                'reset_url': reset_url,
            }
            message = render_to_string('password_reset_email.html', context)
            send_mail(
                'Password Reset',
                message,
                'your_email@example.com',
                [user.email],
                fail_silently=False,
            )
            return render(request, 'forgot_password_sent.html')
        except User.DoesNotExist:
            return render(request, 'forgot_password.html', {'message': 'Invalid email address'})

class PasswordReset(TemplateView):
    template_name = 'password_reset.html'

    def post(self, request, uidb64, token, *args, **kwargs):
        try:
            uid = force_str(urlsafe_base64_decode(uidb64))
            user = User.objects.get(pk=uid)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            user = None

        if user is not None and default_token_generator.check_token(user, token):
            form = PasswordChangeForm(user, request.POST)
            if form.is_valid():
                form.save()
                update_session_auth_hash(request, user)  # Keep user logged in
                return redirect('success')  # Redirect to success page
            else:
                context = {'form': form, 'uidb64': uidb64, 'token': token}  # Pass uidb64 instead of uid
                return render(request, 'password_reset.html', context)
        else:
            return render(request, 'password_reset_invalid.html')

class PasswordChange(TemplateView):
    template_name = 'password_change.html'

    def post(self, request, *args, **kwargs):
        form = PasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            update_session_auth_hash(request, request.user)
            return redirect('success')  # Redirect to success page
        else:
            return render(request, 'password_change.html', {'form': form})

class SuccessView(TemplateView):
    template_name = 'success.html'