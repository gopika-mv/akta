from django.urls import path
from aktaapp.user_views import Logout, indexview ,\
 JoinGroupView, MyGroupsView, LoanApplicationView, LoanRepaymentView, UserNotificationView, admin_message_view,\
     GroupNotificationsView, view_regulation, view_loan

urlpatterns = [
    
    path('',indexview.as_view()),
    path('join', JoinGroupView.as_view()),
    path('myy', MyGroupsView.as_view()),
    path('loan', LoanApplicationView.as_view(), name='loan'),
    path('loan_r', LoanRepaymentView.as_view(), name='loan_r'),
    path('notifications', UserNotificationView.as_view(), name='user_notifications'),
    path('admin_message_view', admin_message_view.as_view(), name='admin_message_view'),
    path('GroupNotificationsView/<int:pk>/', GroupNotificationsView.as_view(), name='GroupNotificationsView'),
    path('view_regulation',view_regulation.as_view()),
    path('view_loan',view_loan.as_view()),
     path('logout',Logout.as_view()),

    ]

def urls():
         return urlpatterns,'user','user'