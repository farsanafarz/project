from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class User(AbstractUser):
    ROLE_CHOICES = [
        ('admin', 'Admin'),
        ('student', 'Student'),
        ('member', 'Member'),
    ]
    role=models.CharField(max_length=40,choices=ROLE_CHOICES,default="student")
    name=models.CharField(max_length=15, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return self.name
    
class Book(models.Model):
    title=models.CharField(max_length=200)
    author=models.CharField(max_length=100)
    category=models.CharField(max_length=50)
    publisher=models.CharField(max_length=100)
    quantity=models.PositiveIntegerField()

    def __str__(self):
        return self.title
    
class Transaction(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name="user_transactions")
    book=models.ForeignKey(Book,on_delete=models.CASCADE,related_name="book_transactions")
    issue_date=models.DateField()
    due_date=models.DateField()
    return_date=models.DateField(null=True,blank=True)
    
    def is_returned(self):
        return self.return_date is not None

    def fine(self):
        if self.return_date and self.return_date > self.due_date:
            days_late = (self.return_date - self.due_date).days
            return days_late * 10  # ₹10 fine per day
        return 0

    def _str_(self):
        return f"{self.user.username} - {self.book.title}"
    
    
class BorrowRequest(models.Model):
    STATUS_CHOICES=[
        ('pending','Pending'),
        ('approved','Approved'),
        ('rejected','Rejected'),
    ] 
    user=models.ForeignKey(User,on_delete=models.CASCADE)
    book=models.ForeignKey(Book,on_delete=models.CASCADE)
    request_date=models.DateField(auto_now_add=True)  
    status=models.CharField(max_length=10,choices=STATUS_CHOICES,default='pending')


class Notification(models.Model):
    TYPE_CHOICES=[
        ('due_date','Due Date'),
        ('fine','Fine'),
        ('general','General'),
    ]

    user=models.ForeignKey(User,on_delete=models.CASCADE)
    message=models.TextField()
    date_sent=models.DateTimeField(auto_now_add=True)
    type=models.CharField(max_length=10,choices=TYPE_CHOICES)

