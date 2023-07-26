from models_app.models import User,Question,Answer
from rest_framework.decorators import api_view,action
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from models_app.serializers import LoginSerializer,RegistrationSerializer,QuestionSerializer
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework import viewsets
import pdb
# Create your views here.

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class LoginUser(APIView):
    def post(self,request):
        data = request.data
        user_id = data.get('user_id')
        email = data.get('email')
        phone_number = data.get('phone_number')
        password = "hasjkdhajkdhajkdhajdhd"

        try:
            user = User.objects.get(id=int(user_id))
            print(user)
            print(user.email)
            # pdb.set_trace()
            auth = authenticate(id=int(user_id),email=email,phone_number=phone_number,password=password)
            print(auth)
            if auth is None:
                return Response(    
                    {"results":"Please Check Email, Username or Password."},
                    status=status.HTTP_400_BAD_REQUEST
                )
            response = get_tokens_for_user(user)
            serializer = LoginSerializer(user)
            return Response({
                "results":serializer.data,
                "tokens":response
                },status=status.HTTP_200_OK)
        
        except User.DoesNotExist:
            return Response(
                {"results":"User Does Not Exists."},
                status= status.HTTP_400_BAD_REQUEST
            )


class RegisterUser(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = RegistrationSerializer
    permission_classes = [AllowAny]


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    http_method_names = ['post']

    def create(self, request, *args, **kwargs):
        data = request.data
        user_id = data.get('user')
        text = data.get('text')
        auditorium = data.get('auditorium')

        serializer = QuestionSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"results":"Question Submitted Successfully"},status=status.HTTP_201_CREATED)
        return Response({"results":"Something Went Wrong"},status=status.HTTP_400_BAD_REQUEST)


