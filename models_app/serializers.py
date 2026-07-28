from models_app.models import User,Question,Answer,Poll,PollOptions,PollAnswer,Event,EventUserBridge,Friends,Auditorium,KeynoteSpeaker,FriendRequest
from rest_framework import serializers
from DOITC.settings import password
import re
import pdb
from rest_framework.validators import UniqueValidator
from django.contrib.auth.password_validation import validate_password


class LoginSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','email']

class RegistrationSerializer(serializers.ModelSerializer):
    # username = serializers.CharField(required=True, validators=[UniqueValidator(queryset=User.objects.all())])
    email = serializers.EmailField(required=True, validators=[UniqueValidator(queryset=User.objects.all())])
    password = serializers.CharField(write_only=True, required=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, required=True)
    
    class Meta(object):
        model = User
        fields = ['id','name','contact_number','email','organisation','industry','password','password2']

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({"password": "Password fields didn't match."})
        return attrs
    
    def create(self, validated_data):
        password_confirm_data = validated_data.pop('password')
        popped_confirm = validated_data.pop('password2')
        user = User.objects.create(**validated_data)
        user.set_password(password_confirm_data)
        user.save()
        return user
    
    # def validate_phone_number(self, value):
    #     # phone_number = value['phone_number']
    #     # value = int(value)
    #     if value:
    #         pattern = re.compile("^[6-9]\d{9}$")
    #         if not pattern.match(value):
    #             raise serializers.ValidationError("Please provide a valid phone number with 10 digits, without any leading 0 or +91 country code.")
    #     return value
    
class EventSerializer(serializers.ModelSerializer):
    has_joined = serializers.SerializerMethodField()
    class Meta(object):
        model = Event
        fields = ['id','event_name','organisation','description','start_date','end_date','eventpdf','photo','coverphoto','created_by','has_joined']
    
    def get_has_joined(self, obj):
        try:
            event_ids = self.context.get('event_ids')
            return obj.id in event_ids 
        except:
            return True

class FriendProfileSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','name','email','location','industry',]
        
class AuditoriumSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = Auditorium
        fields = ['id','event_id','image','video_type','video_url']

class FriendRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = FriendRequest
        fields = ['id', 'sender', 'receiver', 'status', 'created_at']

class FriendsSerializer(serializers.ModelSerializer):
    friend = FriendProfileSerializer(source='friend_id')
    class Meta(object):
        model = Friends
        fields = ['id','user_id','friend_id','friend']

class PeopleDetailsSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','name','contact_number','email','organisation','industry']

class PeopleSerializer(serializers.ModelSerializer):
    details = serializers.SerializerMethodField()
    class Meta(object):
        model = User
        fields = ['id','details']
        
    def get_details(self,obj):
        friend_details = User.objects.get(id=obj.id)
        serializer = PeopleDetailsSerializer(friend_details,many=False)
        return serializer.data

class PeopleFriendsSerializer(serializers.ModelSerializer):
    # friend = FriendProfileSerializer(source='friend_id')
    details = serializers.SerializerMethodField()
    is_friend = serializers.SerializerMethodField()
    class Meta(object):
        model = User
        fields = ['id','is_friend','details']
        
    def get_is_friend(self, obj):
        user_id = self.context['user_id']
        if obj.id == user_id:
            return True
        try:
            check_friend = Friends.objects.get(user_id=user_id,friend_id=obj.id)
            return True
        except Exception as e:
            print(e)
            return False
    
    def get_details(self,obj):
        friend_details = User.objects.get(id=obj.id)
        serializer = FriendProfileSerializer(friend_details,many=False)
        return serializer.data


class KeynoteSpeakerSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = KeynoteSpeaker
        fields = ['id','name','photo','doc','event_id','time']

class QuestionSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = Question
        fields = ['id','user','text','auditorium_id',]

class PollOptionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = PollOptions
        fields = ['id', 'options_text']

class PollSerializer(serializers.ModelSerializer):
    poll_options = PollOptionsSerializer(many=True, source='polloptions_set')
    class Meta(object):
        model = Poll
        fields = ['id','user','question','status','auditorium_id','poll_options']

class PollAnswerSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = PollAnswer
        fields = ['id','user','poll','poll_options']

class OwnProfileSerializer(serializers.ModelSerializer):
    class Meta(object):
        model = User
        fields = ['id','name','contact_number','email','organisation','industry']