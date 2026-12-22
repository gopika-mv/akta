from django.urls import path
from aktaapp.secretary_views import Logout, indexview, CreateGroupView, LoanApplicationListView, LoanApplicationDetailView, LoanApplicationApprovalView, AnnualReportView,\
    SecretaryMessageView, user_verify, user_approve, user_reject, conviner_registration, view_meeting, view_regulation, ViewGroupMembersView, SelectGroupsView
urlpatterns = [
    
    path('',indexview.as_view()),
    path('create_group',CreateGroupView.as_view()), 
    path('loan_applications', LoanApplicationListView.as_view(), name='loan_applications'),
    path('loan_application_detail/<int:pk>/', LoanApplicationDetailView.as_view(), name='loan_application_detail'),
    path('loan_application_approval/<int:pk>/approval/', LoanApplicationApprovalView.as_view(), name='loan_application_approval'),
    path('annual', AnnualReportView.as_view(), name='annual'),
    path('message/', SecretaryMessageView.as_view(), name='secretary_message'),
    path('hai',user_verify.as_view()),
    path('user_approve',user_approve.as_view()),
    path('user_reject',user_reject.as_view()),
    path('conviner_registration',conviner_registration.as_view()),
    path('view_meeting',view_meeting.as_view()),
    path('view_regulation',view_regulation.as_view()),
    path('select_groups',SelectGroupsView.as_view(), name='select_groups'),
    path('view_group_members/<int:group_id>/',ViewGroupMembersView.as_view(), name='view_group_members'),
    path("logout/", Logout.as_view()),
     ]
def urls():
         return urlpatterns,'secretary','secretay'