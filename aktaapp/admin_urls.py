from django.urls import path
from aktaapp.admin_views import   Logout, indexview, regulation, secretary_registration, add_admin_messages

urlpatterns = [
    
   
    path('',indexview.as_view()),
    path('secretary_registration',secretary_registration.as_view()),
    path('regulation',regulation.as_view()),
    path('add_admin_messages',add_admin_messages.as_view()),
    path('logout',Logout.as_view()),
    

    
    ]
def urls():
         return urlpatterns,'admin','admin'