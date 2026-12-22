from django.contrib.auth import  logout
from django.shortcuts import redirect, render
from django.views.generic import TemplateView
from django.shortcuts import render, get_object_or_404
from django.views import View
from django.urls import reverse
from django.http import HttpResponseNotAllowed, HttpResponseRedirect
from django.shortcuts import render
from decimal import Decimal
from django.db.models import Sum
from django.utils.timezone import datetime
from itertools import groupby
from django.contrib.auth.mixins import LoginRequiredMixin
from aktaapp.models import *

class indexview(LoginRequiredMixin,TemplateView):
    template_name='secretary/index.html'
    
    def dispatch(self, request, *args, **kwargs):
        if not request.session.session_key:
            return HttpResponseNotAllowed(['GET'])
        return super().dispatch(request, *args, **kwargs)
    
class CreateGroupView(LoginRequiredMixin,View):
    def get(self, request):
        return render(request, 'secretary/create_group.html')

    def post(self, request):
        Secretary = request.user
        group_name = request.POST['group_name']
        District = request.POST['District']
        locality = request.POST['locality']
        # Get the locality from the form

        if Group.objects.filter(Secretary=Secretary, name=group_name).exists():
            return render(request, 'secretary/create_group.html', {'message': 'Group with the same name already exists.'})

        new_group = Group(Secretary=Secretary, name=group_name, District=District,locality=locality)
        new_group.save()

        return render(request, 'secretary/create_group.html', {'message': 'Group created successfully.'})
    


class LoanApplicationListView(LoginRequiredMixin,View):
    def get(self, request):
        loan_applications = LoanApplication.objects.all()
        return render(request, 'secretary/loan_application_list.html', {'loan_applications': loan_applications})

class LoanApplicationDetailView(LoginRequiredMixin,View):
    def get(self, request, pk):
        loan_application = get_object_or_404(LoanApplication, pk=pk)
        return render(request, 'secretary/loan_application_detail.html', {'loan_application': loan_application})

from django.db import transaction

class LoanApplicationApprovalView(LoginRequiredMixin, View):
    def post(self, request, pk):
        loan_application = get_object_or_404(LoanApplication, pk=pk)

        if request.POST.get('action') == 'approve':
            group = loan_application.group

            # Ensure the group has enough funds to approve the loan
            if group.deposit_amount >= loan_application.loan_amount:
                try:
                    with transaction.atomic():
                        # Deduct the loan amount from the group's deposit
                        group.deposit_amount -= loan_application.loan_amount
                        group.save()

                        # Update the loan application's status and approved loan amount
                        loan_application.status = 'Approved by Secretary'
                        loan_application.approved_loan_amount = loan_application.loan_amount
                        loan_application.save()

                    # Redirect to the loan application detail page
                    return HttpResponseRedirect(reverse('secretary:loan_application_detail', args=[pk]))
                except Exception as e:
                    return render(request, 'secretary/loan_application_detail.html', {
                        'loan_application': loan_application,
                        'error': f'Error processing loan approval: {str(e)}'
                    })

            else:
                return render(request, 'secretary/loan_application_detail.html', {
                    'loan_application': loan_application,
                    'error': 'Insufficient deposit amount.'
                })

class AnnualReportView(LoginRequiredMixin,View):
    def get(self, request):
        # Get the current year
        current_year = datetime.now().year

        # Get all groups
        groups = Group.objects.all()

        # Create a dictionary to store the financial data for each group
        financial_data = {}

        for group in groups:
            # Calculate the total deposit amount for the current year for each group
            total_deposit_amount = group.joinrequest_set.filter(status='approved').aggregate(Sum('deposit_amount'))['deposit_amount__sum'] or Decimal('0.00')

            # Calculate the total approved loan amount for the current year for each group
            total_approved_loan_amount = group.loanapplication_set.filter(date_applied__year=current_year, status='approve Secretary').aggregate(Sum('approved_loan_amount'))['approved_loan_amount__sum'] or Decimal('0.00')

            # Calculate the total loan repayments for the current year for each group
            total_loan_repayments = group.loanapplication_set.filter(date_applied__year=current_year, status='approve Secretary').aggregate(Sum('loan_amount'))['loan_amount__sum'] or Decimal('0.00')

            # Calculate the remaining balance in the group's account
            remaining_balance = total_deposit_amount - total_approved_loan_amount + total_loan_repayments

            # Store the financial data for the current group in the dictionary
            financial_data[group.id] = {
                'group_name': group.name,
                'total_deposit_amount': total_deposit_amount,
                'total_approved_loan_amount': total_approved_loan_amount,
                'total_loan_repayments': total_loan_repayments,
                'remaining_balance': remaining_balance
            }

        # Sort the financial data dictionary by group names
        sorted_financial_data = dict(sorted(financial_data.items(), key=lambda x: x[1]['group_name']))

        # Group the data by the first character of the group names (optional)
        grouped_data = {}
        for key, group in groupby(sorted_financial_data.values(), key=lambda x: x['group_name'][0]):
            grouped_data[key] = list(group)
        return render(request, 'secretary/annual_report.html', {'financial_data': grouped_data, 'year': current_year})
    
    
class SecretaryMessageView(LoginRequiredMixin,View):
    template_name = 'secretary/secretary_message.html'

    def get(self, request):
        tailors = Tailor.objects.all()
        districts = set(tailor.District for tailor in tailors)
        return render(request,'secretary/secretary_message.html', {'districts': districts})

    def post(self, request):
        district = request.POST.get('district')
        message = request.POST.get('message')
        tailors_in_district = Tailor.objects.filter(District=district)
        secretary = request.user

        for tailor in tailors_in_district:
            notification = Notification.objects.create(
                tailor=tailor,
                Secretary=secretary,
                District=district,
                message=message,
            )

        return render(request,'secretary/secretary_message.html')
    
class user_verify(LoginRequiredMixin,TemplateView):
    template_name = 'secretary/user_approvel.html'
    def get_context_data(self, **kwargs):
        context = super(user_verify, self).get_context_data(**kwargs)

        secretary = SecretaryRegistration.objects.get(user_id=self.request.user)
        district = secretary.district
        
        user = Tailor.objects.filter(District=district, user__last_name='0', user__is_staff='0', user__is_active='1')

        context['user'] = user
        return context
    
class user_approve(LoginRequiredMixin,View):
    def dispatch(self, request, *args, **kwargs):

        id = request.GET['id']
        user = User.objects.get(pk=id)
        user.last_name='1'
        user.save()
        return render(request,'secretary/index.html')

class user_reject(LoginRequiredMixin,View):
    def dispatch(self, request, *args, **kwargs):
        id = request.GET['id']
        user = User.objects.get(pk=id)
        user.last_name='1'
        user.is_active='0'
        user.save()
        return render(request,'secretary/index.html')
    
from django.shortcuts import render

class conviner_registration(LoginRequiredMixin,TemplateView):
    template_name = 'secretary/conviner_registration.html'

    def get_context_data(self, **kwargs):
        context = super(conviner_registration, self).get_context_data(**kwargs)
        pd_list = Group.objects.all()
        context['pd_list'] = pd_list
        return context

    def post(self, request, *args, **kwargs):
        fullname = request.POST['name']
        email = request.POST['email']
        phone = request.POST['phone']
        password = request.POST['password']
        group_id = request.POST['group']  # Assuming 'group' is the name attribute of the group select element in your HTML form

        try:
            user = User.objects.create_user(username=email, password=password, first_name=fullname, email=email, last_name='1')
            user.save()

            reg = ConvinerRegistration()
            reg.user = user
            reg.name = fullname
            reg.mobile = phone
            reg.groups_id = group_id  # Set the groups_id field with the selected group's ID
            reg.save()

            usertype = UserType()
            usertype.user = user
            usertype.type = 'conviner'
            usertype.save()

            messages = "Register Successfully."
            return render(request, 'secretary/index.html', {'message': messages})
        except:
            messages = "Username already used!.."
            return render(request, 'secretary/index.html', {'message': messages})
        
        
class view_meeting(LoginRequiredMixin,TemplateView):
    template_name = 'secretary/view_meeting.html'
    def get_context_data(self, **kwargs):
        context = super(view_meeting,self).get_context_data(**kwargs)
        pd_list = ShgMeeting.objects.all()
        context['pd_list'] = pd_list
        return  context
    
class view_regulation(LoginRequiredMixin,TemplateView):
    template_name = 'secretary/view_regulation.html'
    def get_context_data(self, **kwargs):
        context = super(view_regulation,self).get_context_data(**kwargs)
        pd_list = Regulation.objects.all()
        context['pd_list'] = pd_list
        return  context
    
    
class SelectGroupsView(LoginRequiredMixin,View):
    def get(self, request):
        secretary = request.user
        groups = Group.objects.filter(Secretary=secretary)

        return render(request, 'secretary/select_groups.html', {'groups': groups})

class ViewGroupMembersView(LoginRequiredMixin,View):
    def get(self, request, group_id):
        secretary = request.user
        group = Group.objects.get(id=group_id)
        group_members = JoinRequest.objects.filter(group=group, status='approved')

        return render(request, 'secretary/view_group_members.html', {'group': group, 'group_members': group_members})
    
class Logout(View):
    def get(self, request, *args, **kwargs):
        if 'Secretary_id' in request.session:
            del request.session['Secretary_id']
        logout(request)
        return redirect('/')