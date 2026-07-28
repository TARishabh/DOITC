from django.db import models
from django.contrib.auth.models import AbstractUser
from models_app.manager import UserManager
from django.forms import ModelForm
from django import forms
# Create your models here.

class User(AbstractUser):
    name = models.CharField(max_length=50,null=False,blank=False)
    contact_number = models.CharField(max_length=12,null=True,blank=True)
    email = models.EmailField(unique=True,null=False,blank=False)
    organisation = models.CharField(max_length=50,null=False,blank=False)
    location = models.CharField(max_length=125, null=True, blank=True)
    industry = models.CharField(max_length=30,null=True,blank=True)
    created_by =  models.ForeignKey('self', on_delete=models.CASCADE, related_name="user_deleted_by",null=True, blank=True)
    created_time = models.DateTimeField(auto_now_add=True)
    deleted_by = models.ForeignKey('self', on_delete=models.CASCADE,null=True,blank=True)
    is_deleted = models.BooleanField(default=False ,null=True, blank=True)
    deleted_on = models.DateTimeField(null=True, blank=True)

    REQUIRED_FIELDS = ['email']
    objects = UserManager()

    def __str__(self):
        return f'{self.id} , {self.email}'
    
class Friends(models.Model):
    user_id = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name='user_linked')
    friend_id = models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True,related_name='friend_linked')

class FriendRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    )

    sender = models.ForeignKey(User, on_delete=models.SET_NULL,null=True, related_name='sent_friend_requests')
    receiver = models.ForeignKey(User, on_delete=models.SET_NULL,null=True, related_name='received_friend_requests')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username},{self.receiver.username},{self.status}"

class Event(models.Model):
    event_name = models.CharField(max_length = 100,blank=False,null=False)
    organisation = models.CharField(max_length=50,choices=(('Student','Student'),('Entrepreneur','Entrepreneur'),('MSME','MSME'),('Startup','Startup')))
    description = models.TextField()
    start_date = models.DateTimeField()
    end_date = models.DateTimeField()
    eventpdf = models.FileField()
    photo = models.ImageField()
    coverphoto = models.ImageField()
    created_by =  models.ForeignKey(User, on_delete=models.SET_NULL,null=True, blank=True)
    created_time = models.DateTimeField(auto_now_add=True)
    is_deleted = models.BooleanField(default=False ,null=True, blank=True)
    
    def __str__(self) -> str:
        return f'{self.id},{self.event_name}'

class KeynoteSpeaker(models.Model):
    name = models.CharField(max_length = 100,blank=False,null=False) 
    photo = models.ImageField(null=True,blank=True)
    doc = models.CharField(max_length=50, null=True,blank=True)
    event_id = models.ForeignKey(Event,on_delete=models.SET_NULL,null=True)
    time = models.TimeField(null=True,blank=True)
    
    def __str__(self) -> str:
        return f'{self.id},{self.name}'

class EventUserBridge(models.Model):
    event_id = models.ForeignKey(Event,on_delete=models.SET_NULL,null=True)
    user_id = models.ForeignKey(User,on_delete=models.SET_NULL,null=True)

class Auditorium(models.Model):
    event_id = models.ForeignKey(Event,on_delete=models.SET_NULL,null=True)
    image = models.ImageField()
    video_type = models.CharField(max_length=50)
    video_url = models.URLField()
    
    def __str__(self) -> str:
        return f'{self.id},{self.event_id}'

class Question(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    auditorium_id = models.ForeignKey(Auditorium,on_delete=models.SET_NULL,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_answered = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f'{self.text}'

class Answer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Poll(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.TextField()
    status = models.CharField(max_length=30,choices=(('Active','Active'),('Inactive','Inactive'),('No_Status','No_Status')))
    auditorium_id =  models.ForeignKey(Auditorium,on_delete=models.SET_NULL,null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f'{self.question}'


class PollOptions(models.Model):
    poll = models.ForeignKey(Poll,on_delete=models.CASCADE)
    options_text = models.CharField(max_length=200)

    def __str__(self) -> str:
        return f'{self.options_text}'

class PollAnswer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE)
    poll_options = models.ForeignKey(PollOptions,on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)


class PollOptionsForm(ModelForm):
    class Meta:
        model = PollOptions
        fields = ['options_text']
        


class Analytics(models.Model):
    user = models.CharField(max_length=100)
    api = models.CharField(max_length=200)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)

