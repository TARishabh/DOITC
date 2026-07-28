# from datetime import datetime
# from models_app.models import Analytics
# from models_app.models import User
# import pdb

# class AnalyticsMiddleware:
#     pass
#     def __init__(self, get_response):
#         self.get_response = get_response

#     def __call__(self, request):
#         response = self.get_response(request)
#         # user = request.user.email if request.user.email else request.user
#         user = request.user
#         # pdb.set_trace()
#         path = request.path
#         date = datetime.now().date()
#         time = datetime.now().time()
#         url_actions = {
#             '/register_user/': 'register_user',
#             '/login_user/': 'login_user',
#             '/ask_questions/': 'ask_questions',
#             '/list_polls/': 'list_polls',
#             '/list_questions/': 'list_questions',
#             '/submitpoll/': 'submitpoll'
#         }
#         action = url_actions.get(path, None)
#         if action:
#             Analytics.objects.create(user=user, api=path, date=date, time=time)
#         return response
#         # if '/register_user/' in path:
#         #     Analytics.objects.create(user=user, api=path,date=date,time=time)
#         # elif '/login_user/' in path:
#         #     Analytics.objects.create(user=user, api=path,date=date,time=time)
#         # elif '/ask_questions/' in path:
#         #     Analytics.objects.create(user=user, api=path,date=date,time=time)
#         # elif '/list_polls/' in path:
#         #     Analytics.objects.create(user=user, api=path,date=date,time=time)
#         # elif '/list_questions/' in path:
#         #     Analytics.objects.create(user=user, api=path,date=date,time=time)
#         # elif 'submitpoll/' in path:
#         #     Analytics.objects.create(user=user, api=path,date=date,time=time)
#         # else:
#         #     pass
#         # return response