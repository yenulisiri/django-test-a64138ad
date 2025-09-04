from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import UserProfile, Book, Librarian, Transaction
import datetime

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.user_profile = UserProfile.objects.create(user=self.user)

    def test_user_profile_creation(self):
        self.assertEqual(str(self.user_profile), 'testuser')

    def test_book_creation(self):
        book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='1234567890'
        )
        self.assertEqual(str(book), 'Test Book')
        self.assertEqual(book.status, Book.AVAILABLE)

    def test_book_isbn_validation(self):
        with self.assertRaises(ValidationError):
            Book.objects.create(title='Invalid ISBN', author='Author', isbn='123')

    def test_book_update_status(self):
        book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='12345678901'
        )
        book.update_status(Book.BORROWED)
        self.assertEqual(book.status, Book.BORROWED)
        with self.assertRaises(ValueError):
            book.update_status('invalid_status')

    def test_librarian_creation(self):
        librarian = Librarian.objects.create(
            user=self.user,
            name='Test Librarian',
            email='librarian@example.com'
        )
        self.assertEqual(str(librarian), 'Test Librarian')

    def test_transaction_creation(self):
        book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='12345678902'
        )
        due_date = datetime.date.today() + datetime.timedelta(days=7)
        transaction = Transaction.objects.create(
            book=book,
            user=self.user,
            dueDate=due_date
        )
        self.assertEqual(str(transaction), f"Transaction ID: {transaction.transactionId}")

    def test_transaction_calculate_fine(self):
        book = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='12345678903'
        )
        due_date = datetime.date.today()
        return_date = datetime.date.today() + datetime.timedelta(days=2)
        transaction = Transaction.objects.create(
            book=book,
            user=self.user,
            dueDate=due_date,
            returnDate=return_date
        )
        fine = transaction.calculate_fine()
        self.assertEqual(fine, 2.0)

        transaction.returnDate = datetime.date.today() - datetime.timedelta(days=1)
        transaction.save()
        fine = transaction.calculate_fine()
        self.assertEqual(fine, 0.0)