from models_app.models import User,Question,Answer,Poll,PollOptions,PollAnswer
from rest_framework import serializers
from DOITC.settings import password
import re
import pdb

class LoginSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','phone_number']

class RegistrationSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','phone_number','email','organisation_type','qratenumber']

    def validate_phone_number(self, value):
        # phone_number = value['phone_number']
        # value = int(value)
        if value:
            pattern = re.compile("^[6-9]\d{9}$")
            if not pattern.match(value):
                raise serializers.ValidationError("Please provide a valid phone number with 10 digits, without any leading 0 or +91 country code.")
        return value

class QuestionSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = Question
        fields = ['id','user','text','auditorium',]

class PollOptionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PollOptions
        fields = ['id', 'options_text']

class PollSerializer(serializers.ModelSerializer):
    poll_options = PollOptionsSerializer(many=True, source='polloptions_set')
    class Meta(object):
        model = Poll
        fields = ['id','user','question','status','auditorium','poll_options']

class PollAnswerSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = PollAnswer
        fields = ['id','user','poll','poll_options']

        