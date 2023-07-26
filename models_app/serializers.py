from models_app.models import User,Question,Answer
from rest_framework import serializers
import re
import pdb

class LoginSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','phone_number']

class RegistrationSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','phone_number','email']

    def validate_phone_number(self, value):
        # phone_number = value['phone_number']
        # value = int(value)
        if value:
            pattern = re.compile("^[6-9]\d{9}$")
            if not pattern.match(value):
                raise serializers.ValidationError("Phone Number Not accepted")
        return value

    def create(self, validated_data):
        passwordd = 'hasjkdhajkdhajkdhajdhd'
        # password_pass = password 
        normalized_email = validated_data['email'].lower()
        print(normalized_email)
        # pdb.set_trace()
        user = User.objects.create(phone_number=validated_data['phone_number'],email=normalized_email)
        user.set_password(passwordd)
        user.save()
        return user


class QuestionSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = Question
        fields = ['user','text','auditorium']

        