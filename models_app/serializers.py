from django.contrib.auth.models import User
from rest_framework import serializers

# class LoginSerializer(serializers.ModelSerializer):
#     class Meta(object):
#         model = User
#         fields = ['username']

# class RegistrationSerializer(serializers.ModelSerializer):
#     class Meta(object):
#         model = User
#         fields = ['username','password']