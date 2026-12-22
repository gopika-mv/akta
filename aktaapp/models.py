from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.models import AbstractUser, Group
from django.utils import timezone

class UserType(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    type=models.CharField(null=True,max_length=100)
    
class SecretaryRegistration(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    name=models.CharField(null=True,max_length=100)
    mobile=models.CharField(null=True,max_length=100)
    district = models.CharField(null=True, max_length=100)

class Tailor(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    District = models.CharField(null=True, max_length=100)
    name = models.CharField(max_length=100)
    mobile = models.CharField(max_length=100)
    address = models.CharField(max_length=100)
    
class Group(models.Model):
    Secretary = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    name = models.CharField(max_length=100)
    District = models.CharField(null=True, max_length=100)
    locality = models.CharField(null=True, max_length=100)
    max_members = models.PositiveIntegerField(default=20)
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    def update_fields(self, *fields):
        self.save(update_fields=fields)
        
        
class ConvinerRegistration(models.Model):
    groups = models.ForeignKey( Group, on_delete=models.CASCADE, null=True)
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    name=models.CharField(null=True,max_length=100)
    mobile=models.CharField(null=True,max_length=100)
        
class LoanApplication(models.Model):
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    tailor = models.ForeignKey(Tailor, on_delete=models.CASCADE)
    applicant_name = models.CharField(max_length=100)
    loan_amount = models.DecimalField(max_digits=10, decimal_places=2)
    account_number = models.CharField(max_length=18, null=True)
    ifsc = models.CharField(max_length=100)
    date_applied = models.DateField(auto_now_add=True)
    image = models.ImageField(upload_to='loan_applications/')
    status = models.CharField(max_length=60, default='applied')
    approved_loan_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)

    def save(self, *args, **kwargs):
        # Check if the loan amount is within the range of 1000 to 1 lakh
        if not (1000 <= self.loan_amount <= 100000):
            raise ValueError("Loan amount must be between 1000 and 1 lakh.")
        super().save(*args, **kwargs)

class JoinRequest(models.Model):
    tailor = models.ForeignKey(Tailor, on_delete=models.CASCADE)
    group = models.ForeignKey(Group, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, default='pending')
    deposit_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date_applied = models.DateField(auto_now_add=True,null=True)
    
class ShgMeeting(models.Model):
    date=models.DateField(null=True,max_length=100)
    place=models.CharField(null=True,max_length=100)
    location=models.CharField(null=True,max_length=100)
    agenda=models.CharField(null=True,max_length=100)
    
class Regulation(models.Model):
    title = models.CharField(max_length=100)
    description = models.TextField()
    date_created = models.DateTimeField(auto_now_add=True)  

class Notification(models.Model):
    tailor = models.ForeignKey(Tailor, on_delete=models.CASCADE, null=True)
    Secretary = models.ForeignKey(User, on_delete=models.CASCADE, null=True)
    District = models.CharField(max_length=100, null=True)
    message = models.CharField(max_length=100, null=True)
    sent_datetime = models.DateTimeField(auto_now_add=True)
     
class admin_messages(models.Model):
    name=models.CharField(max_length=100,null=True)
    topic=models.CharField(max_length=100,null=True)
    notification=models.CharField(max_length=500,null=True)
    status = models.CharField(max_length=100, null=True)
    
class ConviNotification(models.Model):
    tailor = models.ForeignKey(Tailor, on_delete=models.CASCADE, null=True)
    group = models.ForeignKey(Group, on_delete=models.CASCADE, null=True)
    message = models.CharField(max_length=100, null=True)