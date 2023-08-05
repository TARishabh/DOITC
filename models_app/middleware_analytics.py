from datetime import datetime
from models_app.models import Analytics
from models_app.models import User
import pdb

class AnalyticsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # user = request.user.email if request.user.email else request.user
        user = request.user
        path = request.path
        date = datetime.now().date()
        time = datetime.now().time()
        if ('register_user/' not in path) or ('ask_questions/' not in path) or ('list_polls/' not in path) or ('login_user/' not in path) or ('list_questions/' not in path) or ('submitpoll/' not in path):
            pass
        else:
            Analytics.objects.create(user=user, api=path,date=date,time=time)
        return response