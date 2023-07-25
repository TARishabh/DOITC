from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Question(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    lobby = models.CharField(max_length=100,choices=(('Lobby_1','Lobby_1'),('Lobby_2','Lobby_2')))
    created_at = models.DateTimeField(auto_now_add=True)

class Answer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class Poll(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    question = models.TextField()
    lobby = models.CharField(max_length=100,choices=(('Lobby_1','Lobby_1'),('Lobby_2','Lobby_2')))
    created_at = models.DateTimeField(auto_now_add=True)

class PollOptions(models.Model):
    poll = models.ForeignKey(Poll,on_delete=models.CASCADE)
    options_text = models.CharField(max_length=200)

class PollAnswer(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    poll = models.ForeignKey(Poll, on_delete=models.CASCADE)
    poll_options = models.ForeignKey(PollOptions,on_delete=models.CASCADE)
    answer = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

