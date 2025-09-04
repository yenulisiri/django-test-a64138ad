from django.contrib import admin
from .models import Book, Librarian, Transaction, UserProfile

admin.site.register(Book)
admin.site.register(Librarian)
admin.site.register(Transaction)
admin.site.register(UserProfile)