
from django.http import HttpResponseNotAllowed
from django.contrib.auth import logout
from django.shortcuts import render,redirect
from django.views.generic import TemplateView, View
from aktaapp.models import *
from decimal import Decimal
from django.shortcuts import render, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Notification
from django.utils import timezone
from django.http import HttpResponse

class indexview(LoginRequiredMixin,TemplateView):
    template_name='user/index.html'

    def dispatch(self, request, *args, **kwargs):
        if not request.session.session_key:
            return HttpResponseNotAllowed(['GET'])
        return super().dispatch(request, *args, **kwargs)

class JoinGroupView(View):
    def get(self, request):
        groups = Group.objects.all()
        tailor = Tailor.objects.get(user=request.user)
        requested_groups = JoinRequest.objects.filter(tailor=tailor).values_list('group', flat=True)
        return render(request, 'user/join_group.html', {'groups': groups, 'requested_groups': requested_groups})

    def post(self, request):
        tailor = Tailor.objects.get(user=request.user)
        group_id = request.POST['group_id']
        District = request.POST['District']  # Get the locality from the form

        try:
            group = Group.objects.get(id=group_id)
        except Group.DoesNotExist:
            return render(request, 'user/join_group.html', {'groups': Group.objects.all(), 'message': 'Invalid group ID.'})

        if JoinRequest.objects.filter(tailor=tailor, group=group).exists():
            return render(request, 'user/join_group.html', {'groups': Group.objects.all(), 'message': 'Request already sent for this group.'})

        join_request = JoinRequest(tailor=tailor, group=group)
        join_request.save()

        # Check if the group has reached the required number of join requests
        join_request_count = JoinRequest.objects.filter(group=group, status='pending').count()
        if join_request_count >= 20:
            # Create a new group with a maximum of 20 members
            new_group = Group(Secretary=group.Secretary, name=f"{group.name} - New", max_members=20)
            new_group.save()
            # Move the oldest 20 pending join requests to the new group
            old_pending_requests = JoinRequest.objects.filter(group=group, status='pending').order_by('id')[:20]
            for request in old_pending_requests:
                request.group = new_group
                request.save()

        return render(request, 'user/join_group.html', {'groups': Group.objects.all(), 'message': 'Join request sent successfully.'})


class MyGroupsView(View):
    def get(self, request):
        tailor = Tailor.objects.get(user=request.user)
        my_groups = Group.objects.filter(joinrequest__tailor=tailor, joinrequest__status='approved').distinct()
        deposit_amounts = {}
        for group in my_groups:
            try:
                join_request = JoinRequest.objects.get(tailor=tailor, group=group, status='approved')
                deposit_amounts[group.id] = join_request.deposit_amount
            except JoinRequest.DoesNotExist:
                deposit_amounts[group.id] = None

        approved_join_requests = {}
        for group in my_groups:
            approved_join_requests[group.id] = JoinRequest.objects.filter(group=group, status='approved')

        return render(request, 'user/my_groups.html', {'my_groups': my_groups, 'deposit_amounts': deposit_amounts, 'approved_join_requests': approved_join_requests})

    def post(self, request):
        tailor = Tailor.objects.get(user=request.user)
        group_id = request.POST['group_id']
        deposit_amount = Decimal(request.POST['deposit_amount'])
        try:
            group = Group.objects.get(id=group_id)
        except Group.DoesNotExist:
            my_groups = Group.objects.filter(joinrequest__tailor=tailor, joinrequest__status='approved').distinct()
            return render(request, 'user/my_groups.html', {'my_groups': my_groups, 'message': 'Invalid group ID.'})
        try:
            join_request = JoinRequest.objects.get(tailor=tailor, group=group, status='approved')
        except JoinRequest.DoesNotExist:
            my_groups = Group.objects.filter(joinrequest__tailor=tailor, joinrequest__status='approved').distinct()
            return render(request, 'user/my_groups.html', {'my_groups': my_groups, 'message': 'You are not part of this group.'})

        previous_deposit_amount = group.deposit_amount if group.deposit_amount else Decimal('0')
        updated_deposit_amount = previous_deposit_amount + deposit_amount

        group.deposit_amount = updated_deposit_amount
        group.save()

        join_request.deposit_amount += deposit_amount
        join_request.date_applied = timezone.now()
        join_request.save()

        my_groups = Group.objects.filter(joinrequest__tailor=tailor, joinrequest__status='approved').distinct()
        deposit_amounts = {}
        for group in my_groups:
            try:
                join_request = JoinRequest.objects.get(tailor=tailor, group=group, status='approved')
                deposit_amounts[group.id] = join_request.deposit_amount
            except JoinRequest.DoesNotExist:
                deposit_amounts[group.id] = None

        approved_join_requests = {}
        for group in my_groups:
            approved_join_requests[group.id] = JoinRequest.objects.filter(group=group, status='approved')

        return render(request, 'user/my_groups.html', {'my_groups': my_groups, 'deposit_amounts': deposit_amounts, 'approved_join_requests': approved_join_requests, 'message': 'Deposit amount added successfully.'})

    
class LoanApplicationView(View):

    def get(self, request):
        try:
            tailor = Tailor.objects.get(user=request.user)
        except Tailor.DoesNotExist:
            return HttpResponse("Tailor not found", status=404)
        
        # Get the groups that the tailor has joined (through JoinRequest model)
        join_requests = JoinRequest.objects.filter(tailor=tailor, status='approved')

        if not join_requests:
            return HttpResponse("No approved join requests found for this tailor.", status=404)

        # Get all the groups that the tailor is associated with through JoinRequest
        groups = [join_request.group for join_request in join_requests]
        
        return render(request, 'user/loan_application.html', {'groups': groups})

    def post(self, request):
        try:
            tailor = Tailor.objects.get(user=request.user)
        except Tailor.DoesNotExist:
            return HttpResponse("Tailor not found", status=404)

        group_id = request.POST.get('group_id')
        applicant_name = request.POST.get('applicant_name')
        loan_amount = Decimal(request.POST.get('loan_amount'))
        date_applied = request.POST.get('date_applied')
        account_number = request.POST['account_number']
        ifsc = request.POST.get('ifsc')
        image = request.FILES.get('image')

        # Ensure the group is a part of the tailor's join requests
        try:
            group = Group.objects.get(id=group_id)
        except Group.DoesNotExist:
            # Get groups the tailor is part of via JoinRequest
            groups = Group.objects.filter(id__in=JoinRequest.objects.filter(tailor=tailor).values('group'))
            return render(request, 'user/loan_application.html', {'groups': groups, 'message': 'Invalid group ID.'})

        # Loan amount range check
        if not (1000 <= loan_amount <= 100000):
            groups = Group.objects.filter(id__in=JoinRequest.objects.filter(tailor=tailor).values('group'))
            return render(request, 'user/loan_application.html', {'groups': groups, 'message': 'Loan amount must be between 1000 and 1 lakh.'})

        # Check if the group's deposit amount is sufficient (greater than 1000)
        # if group.deposit_amount < Decimal('1000.00'):
        #     groups = Group.objects.filter(id__in=JoinRequest.objects.filter(tailor=tailor).values('group'))
        #     return render(request, 'user/loan_application.html', {
        #         'groups': groups,   
        #         'message': f"Group deposit amount must be greater than 1000 to apply for a loan. Current deposit: {group.deposit_amount}."
        #     })

        # Check if the join request's deposit amount is sufficient (greater than 1000)
        join_request = JoinRequest.objects.get(tailor=tailor, group=group, status='approved')
        if join_request.deposit_amount < Decimal('1000.00'):
            groups = Group.objects.filter(id__in=JoinRequest.objects.filter(tailor=tailor).values('group'))
            return render(request, 'user/loan_application.html', {
                'groups': groups,   
                'message': f"deposit amount must be greater than 1000 to apply for a loan. Current deposit: {join_request.deposit_amount}."
            })


        # Create the loan application
        loan_application = LoanApplication(
            group=group,
            tailor=tailor,
            applicant_name=applicant_name,
            loan_amount=loan_amount,
            date_applied=date_applied,
            account_number=account_number,
            ifsc=ifsc,
            image=image,
            status='applied'
        )
        loan_application.save()

        return render(request, 'user/index.html', {'message': 'Loan application submitted successfully.'})
    
            
class LoanRepaymentView(View):
    def get(self, request):
        try:
            
            loan_application = LoanApplication.objects.get(tailor__user=request.user, status='Approved by Secretar')
        except LoanApplication.DoesNotExist:
            
            return render(request, 'user/index.html')

        return render(request, 'user/loan_repayment.html', {'loan_application': loan_application})

    def post(self, request):
        try:
            
            loan_application = LoanApplication.objects.get(tailor__user=request.user, status='Approved by Secretar')
        except LoanApplication.DoesNotExist:
            
            return render(request, 'user/no_approved_loan.html')

        
        previous_group_deposit = loan_application.group.deposit_amount
        remaining_loan_amount = loan_application.approved_loan_amount - loan_application.loan_amount

        
        loan_application.group.deposit_amount += loan_application.approved_loan_amount
        loan_application.group.save()
        loan_application.approved_loan_amount = remaining_loan_amount
        loan_application.save()

        return render(request, 'user/loan_repayment.html', {'loan_application': loan_application})
    
    
class UserNotificationView(LoginRequiredMixin, View):
    template_name = 'user/user_notifications.html'

    def get(self, request):
        user_notifications = Notification.objects.filter(tailor__user=request.user)
        return render(request,'user/user_notifications.html', {'notifications': user_notifications})


class admin_message_view(TemplateView):
    template_name = 'user/notification_view.html'

    def get_context_data(self, **kwargs):
        context = super(admin_message_view, self).get_context_data(**kwargs)
        messages = admin_messages.objects.all()
        context['messages'] = messages

        return context
    
    
class GroupNotificationsView(View):
    def get(self, request, pk):
        group = get_object_or_404(Group, id=pk)
        notifications = ConviNotification.objects.filter(group=group)
        return render(request, 'user/group_notifications.html', {'group': group, 'notifications': notifications})
    

class view_regulation(TemplateView):
    template_name = 'user/view_regulation.html'
    def get_context_data(self, **kwargs):
        context = super(view_regulation,self).get_context_data(**kwargs)
        pd_list = Regulation.objects.all()
        context['pd_list'] = pd_list
        return  context
    
class view_loan(TemplateView):
    template_name = 'user/view_loan.html'
    def get_context_data(self, **kwargs):
        context = super(view_loan,self).get_context_data(**kwargs)
        pd_list = LoanApplication.objects.all()
        context['pd_list'] = pd_list
        return  context
    
class Logout(View):
    def get(self, request, *args, **kwargs):
        if 'user_id' in request.session:
            del request.session['user_id']
        logout(request)
        return redirect('/')