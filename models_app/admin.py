from typing import Any
from django.contrib import admin
from django.http.request import HttpRequest
from models_app.models import User,Friends,Auditorium,Question,Answer,Poll,PollOptions,PollAnswer,PollOptionsForm,Analytics,Event,EventUserBridge,KeynoteSpeaker,Auditorium,FriendRequest
from django.http import HttpResponse
import csv
import pyrebase
import requests
import json
import pdb
from django.forms.models import inlineformset_factory
from DOITC.settings import apiKey,authDomain,projectId,storageBucket,messagingSenderId,appId,measurementId,databaseURL
from django.db.models.signals import post_save
from django.dispatch import receiver
from models_app.forms import PollForm,AnswerForm,QuestionForm,PollAnswerForm,QuestionAnswerForm


# Register your models here.

config = {
    'apiKey':str(apiKey),
    'authDomain': str(authDomain),
    'projectId': str(projectId),
    'storageBucket': str(storageBucket),
    'messagingSenderId':str(messagingSenderId),
    'appId': str(appId),
    'measurementId': str(measurementId),
    "databaseURL":str(databaseURL)
}


firebase=pyrebase.initialize_app(config)
authe = firebase.auth()
database=firebase.database()

# def download_user_data(modeladmin, request, queryset):
#     response = HttpResponse(content_type='text/csv')
#     response['Content-Disposition'] = 'attachment; filename="user_data.csv"'

#     writer = csv.writer(response)
#     writer.writerow(['id','phone_number', 'email', 'organisation_type', 'qratenumber'])

#     for user in queryset:
#         writer.writerow([user.id,user.phone_number, user.email, user.organisation_type, user.qratenumber])

#     return response

def download_user_data(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="user_data.csv"'

    field_names = ['id', 'email']

    writer = csv.DictWriter(response, fieldnames=field_names)
    writer.writeheader()

    for user in queryset:
        # writer.writerow({'id': user.id, 'phone_number': user.phone_number,
        #                 'email': user.email, 'organisation_type': user.organisation_type,
        #                 'qratenumber': user.qratenumber})
        writer.writerow({'id': user.id,'email': user.email,})

    return response

def download_question_data(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="question_data.csv"'

    field_names = ['id', 'user', 'text', 'auditorium']

    writer = csv.DictWriter(response, fieldnames=field_names)
    writer.writeheader()

    questions_with_users = Question.objects.select_related('user').filter(id__in=queryset)

    for question in questions_with_users:
        writer.writerow({'id': question.id, 'user': question.user.email,
                        'text': question.text, 'auditorium': question.auditorium})

    return response

download_question_data.short_description = 'Download Selected Questions Data'

def download_answer_data(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="answer_data.csv"'

    field_names = ['id', 'user', 'question', 'text']

    writer = csv.DictWriter(response, fieldnames=field_names)
    writer.writeheader()

    answers_with_related_objects = Answer.objects.select_related('user', 'question').filter(id__in=queryset)

    for answer in answers_with_related_objects:
        writer.writerow({'id': answer.id, 'user': answer.user.email,
                        'question': answer.question.text, 'text': answer.text})

    return response

download_answer_data.short_description = 'Download Selected Answers Data'

def download_poll_data(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="poll_data.csv"'

    field_names = ['id', 'user', 'question', 'status', 'auditorium']

    writer = csv.DictWriter(response, fieldnames=field_names)
    writer.writeheader()

    polls_with_related_objects = Poll.objects.select_related('user').filter(id__in=queryset)

    for poll in polls_with_related_objects:
        writer.writerow({'id': poll.id, 'user': poll.user.email,
                        'question': poll.question, 'status': poll.status,
                        'auditorium': poll.auditorium})

    return response

download_poll_data.short_description = 'Download Selected Poll Data'

def download_poll_answer_data(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="poll_answers_data.csv"'

    field_names = ['id', 'user', 'poll', 'poll_options', 'answer']

    writer = csv.DictWriter(response, fieldnames=field_names)
    writer.writeheader()

    polls_answers_with_related_objects = PollAnswer.objects.select_related('user', 'poll', 'poll_options').filter(id__in=queryset)

    for polls_ans in polls_answers_with_related_objects:
        writer.writerow({'id': polls_ans.id, 'user': polls_ans.user.email,
                        'poll': polls_ans.poll.question, 'poll_options': polls_ans.poll_options.options_text})

    return response

download_poll_data.short_description = 'Download Selected Poll Answer Data'

def download_analytics_data(modeladmin, request, queryset):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="analytics_data.csv"'

    field_names = ['id', 'user', 'api', 'date', 'time']

    writer = csv.DictWriter(response, fieldnames=field_names)
    writer.writeheader()

    for data in queryset:
        writer.writerow({'id': data.id, 'user': data.user,
                        'api': data.api, 'date': data.date, 'time':data.time})

    return response

download_analytics_data.short_description = 'Download Selected Analytics Data'

class UserAdmin(admin.ModelAdmin):
    list_display = ['id', 'email']
    list_filter = ['email',]
    search_fields = ['email',]
    actions = [download_user_data]

admin.site.register(User,UserAdmin)

class FriendsAdmin(admin.ModelAdmin):
    list_display = ['id','user_id','friend_id']

admin.site.register(Friends,FriendsAdmin)

class EventAdmin(admin.ModelAdmin):
    list_display = ['id','event_name']

admin.site.register(Event,EventAdmin)

class KeynoteSpeakerAdmin(admin.ModelAdmin):
    list_display = ['id','name','event_id']
    
admin.site.register(KeynoteSpeaker,KeynoteSpeakerAdmin)

class EventUserBridgeAdmin(admin.ModelAdmin):
    list_display = ['id','event_id','user_id']

admin.site.register(EventUserBridge,EventUserBridgeAdmin)

class AuditoriumAdmin(admin.ModelAdmin):
    list_display = ['id','event_id',]
    # fieldsets = (
    #     (None, {
    #         'fields': ()
    #     }),
    #     ('Advanced options', {
    #         'classes': ('collapse',),
    #         'fields': ('event_id',),
    #     }),
    # )

admin.site.register(Auditorium,AuditoriumAdmin)

class FriendRequestAdmin(admin.ModelAdmin):
    list_display = ['id','sender','receiver','status']

admin.site.register(FriendRequest,FriendRequestAdmin)

class AnswerAdminTabular(admin.TabularInline):
    model = Answer
    max_num = 1
    parent_model = Question
    # form = QuestionAnswerForm
        
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['id','user','text','auditorium_id',]
    list_filter = ['is_answered','text','auditorium_id']
    search_fields = ['id','text','auditorium_id']
    actions = [download_question_data]
    form = QuestionForm
    inlines = [AnswerAdminTabular]
    
    def get_formset(self, request, obj=None, **kwargs):
        # Pass the currently logged-in user to the formset
        formset = super().get_formset(request, obj, **kwargs)
        formset.form.current_user = request.user
        return formset

    def returning_save_model(self, request, obj, form, change):
        # this returns the saved obj id, needed for fireabase, not using super().save_model() method of django.
        obj.save()
        return obj  
    
    def get_form(self, request, obj=None, **kwargs):
        # Set the 'request' attribute to the form
        form = super().get_form(request, obj, **kwargs)
        form.request = request
        return form
    
    def save_model(self, request: Any, obj: Any, form: Any, change: Any) -> None:
        created_obj = self.returning_save_model(request, obj, form, change)
        self.created_question_id = created_obj.id
        question_with_related_objects = Question.objects.get(id=obj.id)

        data = {
            'id': question_with_related_objects.id,
            'user': question_with_related_objects.user.id,
            'email':question_with_related_objects.user.email,
            'text': question_with_related_objects.text,
            'auditorium':question_with_related_objects.auditorium_id.id,
        }

        test = database.child('question').child(str(obj.id)).set(data)
        return created_obj
    
    def save_related(self, request: Any, form: Any, formsets: Any, change: Any) -> None:
        super().save_related(request, form, formsets, change)

        if change and hasattr(self, 'created_question_id'):
            answer = Answer.objects.get(question=self.created_question_id)
            data = {
                'id': answer.id,
                'user_id':answer.user.id,
                'question_id':answer.question.id,
                'question': answer.question.text,
                'text': answer.text,
            }
            test = database.child('answers').child(str(answer.id)).set(data)
        # return super().save_related(request, form, formsets, change)


admin.site.register(Question,QuestionAdmin)




class AnswerAdmin(admin.ModelAdmin):
    list_display = ['id','user','question','text']
    list_filter = ['user','question','text']
    search_fields = ['id','text']
    form = AnswerForm
    actions = [download_answer_data]

    def returning_save_model(self, request, obj, form, change):
        # this returns the saved obj id, needed for fireabase, not using super().save_model() method of django.
        obj.save()
        return obj  

    def get_form(self, request, obj=None, **kwargs):
        # Set the 'request' attribute to the form
        form = super().get_form(request, obj, **kwargs)
        form.request = request
        return form
    
    def save_model(self, request: Any, obj: Any, form: Any, change: Any) -> None:

        created_obj = self.returning_save_model(request, obj, form, change)
        answer_with_related_objects = Answer.objects.select_related('user', 'question').get(id=obj.id)

        data = {
            'id': answer_with_related_objects.id,
            'user_id':answer_with_related_objects.user.id,
            'user': answer_with_related_objects.user.email,
            'question_id':answer_with_related_objects.question.id,
            'question': answer_with_related_objects.question.text,
            'text': answer_with_related_objects.text,
        }

        test = database.child('answers').child(str(obj.id)).set(data)

        return created_obj


admin.site.register(Answer,AnswerAdmin)

class PollOptionsInline(admin.TabularInline):
    model = PollOptions
    extra = 3
    parent_model = Poll
    form = PollOptionsForm
    # formset = inlineformset_factory(parent_model=Poll, model=PollOptions, form=PollOptionsForm,max_num=5,extra=3)


class PollAdmin(admin.ModelAdmin):
    list_display = ['id','user','question','auditorium_id']
    inlines = [PollOptionsInline]
    form = PollForm

    def returning_save_model(self, request, obj, form, change):
        # this returns the saved obj id, needed for fireabase, not using super().save_model() method of django.
        obj.save()
        return obj

    def save_model(self, request, obj, form, change):
        created_obj = self.returning_save_model(request, obj, form, change)
        self.created_poll_id = created_obj.id
        
        if change and 'status' in form.changed_data and obj.status == 'Inactive':
            options_list = []
            poll_options = PollOptions.objects.filter(poll=obj)
            actual_path = f'polls/{obj.id}/'
            # test = database.child(actual_path).get().val()
            # options_list = [{"id": option.id, "text": option.options_text, "count": PollAnswer.objects.filter(poll_options=option).count()} for option in poll_options]
            # for option in poll_options:
            #     option_count = PollAnswer.objects.filter(poll_options=option).count()
            #     test = {"id":option.id,"text":option.options_text,"count":option_count}
            #     options_list.append(test)
            # options_update = database.child(actual_path).update({"options":options_list})
            # status_update = database.child(actual_path).update({"status":'Inactive'})

        return created_obj
    
    def get_form(self, request, obj=None, **kwargs):
        # Set the 'request' attribute to the form
        form = super().get_form(request, obj, **kwargs)
        form.request = request
        return form
        
    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)
        if hasattr(self, 'created_poll_id'):
            if change and 'status' in form.changed_data:
                return 
            # poll_options_related = PollOptions.objects.select_related('poll').filter(poll=self.created_poll_id)
            # options_list = []
            # poll_options = PollOptions.objects.filter(poll=self.created_poll_id)
            # options_list = [{"id": option.id, "text": option.options_text} for option in poll_options]
            # users_related = Poll.objects.select_related('user').get(id=self.created_poll_id)

            # data = {
            #     'id': self.created_poll_id,
            #     'user': users_related.user.email,
            #     'question': users_related.question,
            #     'status': users_related.status,
            #     'auditorium': users_related.auditorium_id.id,
            #     'options':options_list
            # }
            # test = database.child('polls').child(str(self.created_poll_id)).set(data)


admin.site.register(Poll,PollAdmin)
class PollOptionsAdmin(admin.ModelAdmin):
    list_display = ['id','poll','options_text']

# @receiver(post_save, sender=Poll)
# def create_poll_options(sender, instance, created, **kwargs):
#     print(sender)
#     print(instance)
#     print(created)
#     print(**kwargs)
#     if created:  # Check if it's a new Poll instance
#         # Create related PollOptions here
#         for _ in range(3):  # Create 3 initial PollOptions for each new Poll instance
#             PollOptions.objects.create(poll=instance)

#         # Now you can call the function to save the data to Firebase here
#         # save_data_to_firebase(instance)  # Call your Firebase saving function

#         # No need to return anything from this signal receiver function

admin.site.register(PollOptions,PollOptionsAdmin)

class PollAnswerAdmin(admin.ModelAdmin):
    list_display = ['id','user','poll','poll_options']
    list_filter = ['id','user','poll','poll_options',]
    search_fields = ['id','user','poll','poll_options',]
    actions = [download_poll_answer_data]
    form = PollAnswerForm

    def get_form(self, request, obj=None, **kwargs):
        # Set the 'request' attribute to the form
        form = super().get_form(request, obj, **kwargs)
        form.request = request
        return form

admin.site.register(PollAnswer,PollAnswerAdmin)


class AnalyticsAdmin(admin.ModelAdmin):
    list_display = ['id','user','api','date','time']
    list_filter = ['id','user','api','date','time']
    search_fields = ['id','user','api','date','time']
    actions = [download_analytics_data]
    


admin.site.register(Analytics,AnalyticsAdmin)

# TODO POLLOPTIONS SAVE KARANE HAI, POLL KE SAATH
# SAVE MODEL KE TIME PE POLL SAVE HO RAHE

        # # data = {
        # #     'id': poll_with_related_user.id,
        # #     'user': poll_with_related_user.user.email,
        # #     'question': poll_with_related_user.question,
        # #     'status': poll_with_related_user.status,
        # #     'auditorium': poll_with_related_user.auditorium,
        # #     # 'options'
        # # }

        # # test = database.child('polls').child(str(obj.id)).set(data)


#  @receiver(post_save, sender=Poll)
    # def send_poll_to_firebase(sender, instance, created, **kwargs):
    #     # pdb.set_trace()
    #     if created:  # Check if it's a new Poll instance
    #         # Access the newly created Poll instance and its related options using 'instance'
    #         poll_id = instance.id
    #         user_email = instance.user.email
    #         question = instance.question
    #         status = instance.status
    #         auditorium = instance.auditorium

    #         print(instance.id)
            
    #         kid = PollOptions.objects.all().count()
    #         print(kid)
    #         for i in kid:
    #             print(i.id)
    #             print(i.poll.id)
    #             print(instance.id)
    #             print(i.poll.id==instance.id)

    #         test = PollOptions.objects.filter(poll_id=instance.id)
    #         print(test)

            # data = {
            #     'id': poll_id,
            #     'user': user_email,
            #     'question': question,
            #     'status': status,
            #     'auditorium': auditorium,
            #     # 'options': options
            # }

            # print(data)


# Invoke-RestMethod -Uri "https://your-firebase-project.firebaseio.com/.json" -Method Delete
# Invoke-RestMethod -Uri "https://doitcproject-default-rtdb.firebaseio.com/.json" -Method Delete