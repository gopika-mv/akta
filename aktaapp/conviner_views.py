from django.contrib.auth import  logout
from django.http import HttpResponseNotAllowed
from django.shortcuts import render,redirect
from django.views.generic import TemplateView
from aktaapp.models import Group, JoinRequest, LoanApplication, ShgMeeting, ConviNotification, Tailor, Regulation, User,ConvinerRegistration
from django.views import View
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.mixins import LoginRequiredMixin

class indexview(LoginRequiredMixin,TemplateView):
    template_name='conviner/index.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.session_key:
            return HttpResponseNotAllowed(['GET'])
        return super().dispatch(request, *args, **kwargs)
    
def view_pending_join_requests(request):
    user = request.user
    conviner = ConvinerRegistration.objects.get(user=user)
    conviner_group = conviner.groups

    pending_requests = JoinRequest.objects.filter(group=conviner_group,status='pending')

    return render(request, 'conviner/pending_join_requests.html', {'pending_requests': pending_requests})



class AcceptJoinRequestView(View):
    def get(self, request):
        try:
            id = request.GET['id']
            join_request = JoinRequest.objects.get(id=id)
            join_request.status = 'approved'
            join_request.save()
            group = join_request.group
            # Check if the group has reached the required number of join requests
            join_request_count = JoinRequest.objects.filter(group=group, status='approved').count()
            if join_request_count >= 3:
                # Create a new group with a maximum of 20 members
                new_group = Group(convenor=group.convenor, name=f"{group.name} - New", max_members=3)
                new_group.save()
                # Move the oldest 20 approved join requests to the new group
                old_approved_requests = JoinRequest.objects.filter(group=group, status='approved').order_by('id')[:3]
                for request in old_approved_requests:
                    request.group = new_group
                    request.save()
        except JoinRequest.DoesNotExist:
            pass
        return render(request, 'conviner/pending_join_requests.html')

class RejectJoinRequestView(View):
    def get(self, request):
        try:
            id = request.GET['id']
            join_request = JoinRequest.objects.get(id=id)
            join_request.status = 'rejected'
            join_request.save()
        except JoinRequest.DoesNotExist:
            pass
        return render(request, 'conviner/pending_join_requests.html')
    
    
def view_pending_loan_applications(request):
    pending_applications = LoanApplication.objects.filter(status='applied').select_related('tailor')
    return render(request, 'conviner/pending_loan_applications.html', {'pending_applications': pending_applications})

class AcceptLoanApplicationView(View):
    def get(self, request):
        try:
            id = request.GET['id']
            loan_application = LoanApplication.objects.get(id=id)
            loan_application.status = 'approved'
            loan_application.save()

        except LoanApplication.DoesNotExist:
            pass
        return render(request, 'conviner/pending_loan_applications.html')

class RejectLoanApplicationView(View):
    def get(self, request):
        try:
            id = request.GET['id']
            loan_application = LoanApplication.objects.get(id=id)
            loan_application.status = 'rejected'
            loan_application.save()

        except LoanApplication.DoesNotExist:
            pass
        return render(request, 'conviner/pending_loan_applications.html')
    
    
class Add_meeting(TemplateView):
    template_name='conviner/addmeeting.html'  

    def post(self , request,*args,**kwargs):
        date = request.POST['date']
        place =request.POST['place']
        agenda=request.POST['agenda']
        location=request.POST['location']
        table_dev= ShgMeeting()
        table_dev.date=date
        table_dev.place=place
        table_dev.agenda=agenda
        table_dev.location=location
        table_dev.save()
        return render(request, 'conviner/index.html', {'message': "successfully added"})
    

class SendNotificationView(View):
    def get(self, request):
        user = request.user
        conviner = ConvinerRegistration.objects.get(user=user.id)
        conviner_group = conviner.groups.id
        groups = Group.objects.filter(id=conviner_group)
        return render(request, 'conviner/convener_notification.html', {'groups': groups})

    def post(self, request):
        group_id = request.POST.get('group_id')
        message = request.POST.get('message')

        group = get_object_or_404(Group, id=group_id)

        # Save the notification message for the respective group
        notification = ConviNotification(group=group, message=message)
        notification.save()

        # Optionally, you can also send emails or notifications to the group members here

        return render(request, 'conviner/convener_notification.html')
    
    
class view_regulation(TemplateView):
    template_name = 'conviner/view_regulation.html'
    def get_context_data(self, **kwargs):
        context = super(view_regulation,self).get_context_data(**kwargs)
        pd_list = Regulation.objects.all()
        context['pd_list'] = pd_list
        return  context


class SelectGroupsView(LoginRequiredMixin, View):
    def get(self, request):
        groups = Group.objects.filter(convinerregistration__user=request.user)
        return render(request, 'conviner/select_groups.html', {'groups': groups})

class ViewGroupMembersView(View):
    def get(self, request, group_id):
        group = Group.objects.get(id=group_id)
        group_members = JoinRequest.objects.filter(group=group, status='approved')

        for group_member in group_members:
            try:
                loan_application = LoanApplication.objects.get(group=group, tailor=group_member.tailor)
                group_member.approved_loan_amount = loan_application.approved_loan_amount
            except LoanApplication.DoesNotExist:
                group_member.approved_loan_amount = None

        return render(request, 'conviner/view_group_members.html', {'group': group, 'group_members': group_members})
    
class Logout(View):
    def get(self, request, *args, **kwargs):
        if 'conviner_id' in request.session:
            del request.session['conviner_id']
        logout(request)
        return redirect('/')

