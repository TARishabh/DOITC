from django.db import models
from django.contrib.auth.models import AbstractUser
from models_app.manager import UserManager
from django.forms import ModelForm
# Create your models here.

class User(AbstractUser):
    username = None
    phone_number = models.CharField(max_length=13,unique=True)
    email = models.EmailField(unique=True)
    organisation_type = models.CharField(max_length=50,choices=(('Student','Student'),('Entrepreneur','Entrepreneur'),('MSME','MSME'),('Startup','Startup')))
    qratenumber = models.CharField(max_length=30,blank=True,null=True)

    USERNAME_FIELD = 'phone_number'
    REQUIRED_FIELDS = ['email']
    objects = UserManager()

    def __str__(self):
        return f'{self.id} , {self.phone_number}, {self.email}'

class Question(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    auditorium = models.CharField(max_length=100,choices=(('auditorium_1','auditorium_1'),('auditorium_2','auditorium_2')))
    created_at = models.DateTimeField(auto_now_add=True)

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
    auditorium = models.CharField(max_length=100,choices=(('auditorium_1','auditorium_1'),('auditorium_2','auditorium_2')))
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
    user = models.CharField(max_length=30)
    api = models.CharField(max_length=200)
    date = models.DateField(auto_now_add=True)
    time = models.TimeField(auto_now_add=True)


from django import forms

class PollForm(forms.ModelForm):
    class Meta:
        model = Poll
        exclude = ()  # Include all fields except the 'user' field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].widget = forms.HiddenInput()  # Hide the user field
        if not self.instance.pk:  # Check if it's a new Poll instance
            self.fields['user'].initial = self.current_user_id

    @property
    def current_user_id(self):
        # Access the currently logged-in user and return its id
        return self.current_user.pk

    @property
    def current_user(self):
        # Access the currently logged-in user and return it
        return self.request.user