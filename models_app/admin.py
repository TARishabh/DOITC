from django.contrib import admin
from .models import Question,Answer,Poll,PollOptions,PollAnswer

# Register your models here.
# admin.site.register(User)

class QuestionAdmin(admin.ModelAdmin):
    list_display = ['id','user','text','lobby']

admin.site.register(Question,QuestionAdmin)

class AnswerAdmin(admin.ModelAdmin):
    list_display = ['id','user','question','text']

admin.site.register(Answer,AnswerAdmin)

class PollAdmin(admin.ModelAdmin):
    list_display = ['id','user','question','lobby']

admin.site.register(Poll,PollAdmin)

class PollOptionsAdmin(admin.ModelAdmin):
    list_display = ['id','poll','options_text']

admin.site.register(PollOptions,PollOptionsAdmin)

class PollAnswerAdmin(admin.ModelAdmin):
    list_display = ['id','user','poll','poll_options','answer']

admin.site.register(PollAnswer,PollAnswerAdmin)
