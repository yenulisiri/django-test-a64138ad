from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')

    def __str__(self):
        return self.user.username

class Book(models.Model):
    bookId = models.AutoField(primary_key=True)
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True, validators=[MinLengthValidator(10)])
    AVAILABLE = 'available'
    BORROWED = 'borrowed'
    STATUS_CHOICES = [
        (AVAILABLE, 'Available'),
        (BORROWED, 'Borrowed'),
    ]
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=AVAILABLE)

    def __str__(self):
        return self.title

    def update_status(self, new_status):
        if new_status in [choice[0] for choice in self.STATUS_CHOICES]:
            self.status = new_status
            self.save()
        else:
            raise ValueError("Invalid status")

class Librarian(models.Model):
    librarianId = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='librarian')
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)

    def __str__(self):
        return self.name

class Transaction(models.Model):
    transactionId = models.AutoField(primary_key=True)
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='transactions')
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    borrowDate = models.DateField(auto_now_add=True)
    dueDate = models.DateField()
    returnDate = models.DateField(null=True, blank=True)
    fine = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def calculate_fine(self):
        if self.returnDate and self.returnDate > self.dueDate:
            delta = self.returnDate - self.dueDate
            self.fine = delta.days * 1.0  # $1 per day
            self.save()
            return self.fine
        return 0.0

    def __str__(self):
        return f"Transaction ID: {self.transactionId}"