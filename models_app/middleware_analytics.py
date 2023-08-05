from datetime import datetime
from models_app.models import Analytics
from models_app.models import User
import pdb
from django.utils.deprecation import MiddlewareMixin

class AnalyticsMiddleware(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        # Perform analytics-related operations here
        user = request.user
        path = request.path
        date = datetime.now().date()
        time = datetime.now().time()
        if ('register_user/' not in path) or ('ask_questions/' not in path) or ('list_polls/' not in path) or ('login_user/' not in path) or ('list_questions/' not in path) or ('submitpoll/' not in path):
            pass
        else:
            Analytics.objects.create(user=user, api=path,date=date,time=time)


        # if ('admin') in path or ('static') in path or ('/*') in path or ('/favicon.ico') in path:
        #     pass
        # else:



# class AnalyticsMiddleware:
#     def __init__(self, get_response):
#         self.get_response = get_response

#     def __call__(self, request):
#         response = self.get_response(request)
#         # user = request.user.email if request.user.email else request.user
#         try:
#             if str(type(request.user)) == "<class 'int'>":
#                 user_id = request.user
#             else:
#                 user_id = request.user.id

#             requested_user = User.objects.get(id=int(user_id))
#             user = requested_user.email
#         except:
#             user = "AnonymousUser"
#         api_path = request.path
#         if ('admin') in api_path or ('static') in api_path or ('/*') in api_path or ('/favicon.ico') in api_path:
#             return response
#         date = datetime.now().date()
#         time = datetime.now().time()
#         Analytics.objects.create(user=user, api=api_path, date=date, time=time)
#         return response