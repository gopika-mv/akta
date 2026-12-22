from django.contrib.auth import logout
from django.http import HttpResponseNotAllowed
from django.shortcuts import render,redirect
from django.contrib.auth.models import auth,User
from django.contrib.auth import login
from django.views.generic import TemplateView
from django.views import View
from datetime import datetime
from aktaapp.models import Regulation, UserType, SecretaryRegistration, admin_messages
# Create your views here.
class indexview(TemplateView):
    template_name='admin/index.html'
    
    def dispatch(self, request, *args, **kwargs):
        if not request.session.session_key:
            return HttpResponseNotAllowed(['GET'])
        return super().dispatch(request, *args, **kwargs)
              
class secretary_registration(TemplateView):
    template_name = 'admin/secretary_registration.html'
    
    def post(self, request, *args, **kwargs):
        fullname = request.POST['name']
        username = request.POST['username']
        email = request.POST['email']
        phone = request.POST['phone']
        district = request.POST['district']
        password = request.POST['password']

        try:
            user = User.objects.create_user(username=username, password=password, first_name=fullname, email=email, last_name='1')
            user.save()
            reg = SecretaryRegistration()
            reg.user = user
            reg.name=fullname
            reg.district=district
            reg.mobile = phone
       
            reg.save()
            usertype = UserType()
            usertype.user = user
            usertype.type = 'secretary'
            usertype.save()
            messages = "Register Successfully."

            return render(request, 'admin/index.html', {'message': messages})
        except:
            messages = "Username already used!.."
            return render(request, 'admin/secretary_registration.html', {'message': messages})
        

class regulation(TemplateView):
    template_name = 'admin/addregulation.html'

    def post(self, request, *args, **kwargs):
        title= request.POST['title']
        description=request.POST['description']
        date_created=request.POST['date_created']
        
        reg= Regulation()
        reg.title=title
        reg.description=description
        reg.date_created=date_created
        reg.status = 'added'
        reg.save()
        return render(request, 'admin/index.html', {'message': "regulations added.."})
    
    
class add_admin_messages(TemplateView):
    template_name = 'admin/admin_notification.html'

    def post(self, request):
        name= request.POST['name']
        email=request.POST['email']
        topic=request.POST['topic']
        notification=request.POST['notification']

        feed = admin_messages()
        feed.name=name
        feed.email=email
        feed.topic=topic
        feed.notification=notification
        feed.status = 'added'
        feed.save()
        return render(request, 'admin/index.html', {'message': "notification added"})
    
class Logout(View):
    def get(self, request, *args, **kwargs):
        if 'admin_id' in request.session:
            del request.session['admin_id']
        logout(request)
        return redirect('/')