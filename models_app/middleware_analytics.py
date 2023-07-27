from datetime import datetime
from models_app.models import Analytics
import pdb

class AnalyticsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        user = request.user.email if request.user.is_authenticated else request.user
        api_path = request.path
        if api_path.startswith('/admin/') or api_path.startswith('/static/') or api_path.startswith('/*') or api_path.startswith('/favicon.ico'):
            return response
        date = datetime.now().date()
        time = datetime.now().time()
        Analytics.objects.create(user=user, api=api_path, date=date, time=time)
        return response