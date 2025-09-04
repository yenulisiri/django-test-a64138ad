from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import UserProfile, Book, Librarian, Transaction
from testapp.serializers import UserSerializer, UserProfileSerializer, BookSerializer, LibrarianSerializer, TransactionSerializer, ReturnBookSerializer
import datetime

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='12345678904'
        )
        self.librarian = Librarian.objects.create(user=self.user, name="Lib", email="lib@example.com")
        self.due_date = datetime.date.today() + datetime.timedelta(days=7)

    def test_user_serializer_valid_data(self):
        data = {'username': 'newuser', 'email': 'new@example.com', 'password': 'newpassword'}
        serializer = UserSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        user = serializer.save()
        self.assertEqual(user.username, 'newuser')
        self.assertIsNotNone(UserProfile.objects.get(user=user))

    def test_user_serializer_invalid_data(self):
         data = {'username': 'testuser', 'email': 'test@example.com', 'password': 'testpass123'}  # Duplicate User
         serializer = UserSerializer(data=data)
         self.assertFalse(serializer.is_valid())
         self.assertIn('username', serializer.errors)

    def test_book_serializer_valid_data(self):
        data = {'title': 'New Book', 'author': 'New Author', 'isbn': '98765432109'}
        serializer = BookSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        book = serializer.save()
        self.assertEqual(book.title, 'New Book')

    def test_book_serializer_invalid_data(self):
        data = {'title': 'New Book', 'author': 'New Author', 'isbn': '123'}
        serializer = BookSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('isbn', serializer.errors)

    def test_transaction_serializer_valid_data(self):
        data = {'book': self.book.bookId, 'dueDate': self.due_date}
        serializer = TransactionSerializer(data=data)
        serializer.is_valid(raise_exception=True)
        transaction = serializer.save(user=self.user)

        self.assertEqual(transaction.book, self.book)
        self.assertEqual(transaction.user, self.user)
        self.assertEqual(self.book.status, Book.BORROWED)

    def test_transaction_serializer_invalid_data(self):
        self.book.status = Book.BORROWED
        self.book.save()
        data = {'book': self.book.bookId, 'dueDate': self.due_date}
        serializer = TransactionSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertEqual(serializer.errors['non_field_errors'][0], 'Book is not available.')

    def test_return_book_serializer_valid_data(self):
        data = {'returnDate': datetime.date.today()}
        serializer = ReturnBookSerializer(data=data)
        self.assertTrue(serializer.is_valid())

    def test_return_book_serializer_invalid_data(self):
        data = {'returnDate': 'invalid date'}
        serializer = ReturnBookSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('returnDate', serializer.errors)