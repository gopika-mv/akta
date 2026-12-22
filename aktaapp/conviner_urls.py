from django.urls import path
from aktaapp.conviner_views import Logout, indexview,\
    view_pending_join_requests, AcceptJoinRequestView, RejectJoinRequestView, AcceptLoanApplicationView,\
        view_pending_loan_applications,RejectLoanApplicationView, Add_meeting, SendNotificationView, view_regulation, ViewGroupMembersView, SelectGroupsView

urlpatterns = [
    
   
    path('',indexview.as_view()),
    path('abc', view_pending_join_requests),
    path('AcceptJoinRequestView', AcceptJoinRequestView.as_view()),
    path('RejectJoinRequestView', RejectJoinRequestView.as_view()),
    path('bbc', view_pending_loan_applications),
    path('AcceptLoanApplicationView', AcceptLoanApplicationView.as_view()),
    path('RejectLoanApplicationView', RejectLoanApplicationView.as_view()),
    path('Add_meeting',Add_meeting.as_view()),
    path('SendNotificationView', SendNotificationView.as_view(), name='SendNotificationView'),
    path('view_regulation',view_regulation.as_view()),
    # path('user_verify',user_verify.as_view()),
    # path('user_approv',user_approv.as_view()),
    # path('user_rejec',user_rejec.as_view()),
    path('select_groups',SelectGroupsView.as_view(), name='select_groups'),
    path('view_group_members/<int:group_id>/',ViewGroupMembersView.as_view(), name='view_group_members'),
    path("logout/", Logout.as_view()),

]
def urls():
         return urlpatterns,'conviner','conviner'