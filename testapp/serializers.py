from rest_framework import serializers
from .models import Book, Librarian, Transaction, UserProfile
from django.contrib.auth.models import User
from django.utils import timezone

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        UserProfile.objects.create(user=user)
        return user

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'

class BookSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = '__all__'

class LibrarianSerializer(serializers.ModelSerializer):
    class Meta:
        model = Librarian
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = '__all__'

    def validate(self, data):
        """
        Check if the book is available before creating a transaction.
        """
        book = data['book']
        if book.status != Book.AVAILABLE:
            raise serializers.ValidationError("Book is not available.")
        return data

    def create(self, validated_data):
        book = validated_data['book']
        book.status = Book.BORROWED
        book.save()
        return super().create(validated_data)

class ReturnBookSerializer(serializers.Serializer):
    returnDate = serializers.DateField()