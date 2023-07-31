from datetime import datetime
from models_app.models import Analytics
import pdb

class AnalyticsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        # user = request.user.email if request.user.email else request.user
        try:
            user = request.user.email
        except:
            user = "AnonymousUser"
        api_path = request.path
        if ('admin') in api_path or ('static') in api_path or ('/*') in api_path or ('/favicon.ico') in api_path:
            return response
        date = datetime.now().date()
        time = datetime.now().time()
        Analytics.objects.create(user=user, api=api_path, date=date, time=time)
        return response