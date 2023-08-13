from models_app.models import User,Question,Answer,Poll,PollAnswer,Analytics
from rest_framework.decorators import api_view,action
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from models_app.serializers import LoginSerializer,RegistrationSerializer,QuestionSerializer,PollSerializer,PollAnswerSerializer
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
import pdb
from rest_framework.decorators import permission_classes
import pyrebase
from DOITC.settings import password
from DOITC.settings import apiKey,authDomain,projectId,storageBucket,messagingSenderId,appId,measurementId,databaseURL
from django.views.decorators.csrf import csrf_exempt

# Create your views here.
#TODO ANONYMOUS USER IN ANALYTICS, EMAIL DURING LOGIN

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

def responsegenerator(status, results=None, message=None, errors=None):
    response_data = {"statusCode": status}
    
    if results is not None:
        response_data["results"] = results

    if message is not None:
        response_data["message"] = message

    if errors is not None:
        response_data["errors"] = errors

    return response_data

firebase=pyrebase.initialize_app(config)
authe = firebase.auth()
database=firebase.database()

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }

class LoginUser(APIView):
    @csrf_exempt
    def post(self,request):
        data = request.data
        phone_number = data.get('phone_number')
        try:
            user = User.objects.get(phone_number=str(phone_number))
            # auth = authenticate(phone_number=phone_number,password=password)
            # print(auth)
            # if auth is None:
                # return Response(    
                    # {"results":"Please Check Email, Username or Password."},
                    # status=status.HTTP_400_BAD_REQUEST
                # )
            response = get_tokens_for_user(user)
            serializer = LoginSerializer(user)
            response_data = serializer.data
            response_data['email'] = user.email
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=response_data,)
            actual_response['tokens'] = response
            Analytics.objects.create(user=str(user),api='/login_user/')
            return Response(actual_response)
        
        except User.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="Mobile number is not registered or wrong. Please register or check your mobile number")
            return Response(actual_response)

class RegisterUser(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = RegistrationSerializer

    @csrf_exempt
    def create(self, request, *args, **kwargs):
        data = request.data
        if data.get('organisation_type') == 'Startup' and data.get('qratenumber') == None:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="Startups Must Give QrateNumber")
            return Response(actual_response)
        serializer = RegistrationSerializer(data=data)
        if serializer.is_valid():
            test = serializer.save()
            user = User.objects.get(id=int(test.id))
            response = get_tokens_for_user(user)
            actual_response = responsegenerator(status=status.HTTP_201_CREATED,results=serializer.data,message="User Registered Successfully")
            actual_response['tokens'] = response
            Analytics.objects.create(user=str(user),api='/register_user/')
            return Response(actual_response)
        actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
        return Response(actual_response)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer
    # permission_classes = [IsAuthenticated]
    @csrf_exempt
    def create(self, request, *args, **kwargs):
        # pdb.set_trace()
        try:
            data = request.data
            serializer = QuestionSerializer(data=data)
            if serializer.is_valid():
                saved_serializer = serializer.save()
                question_with_related_objects = Question.objects.get(id=saved_serializer.id)

                data = {
                    'id': question_with_related_objects.id,
                    'user': question_with_related_objects.user.id,
                    'email':question_with_related_objects.user.email,
                    'text': question_with_related_objects.text,
                    'auditorium':question_with_related_objects.auditorium,
                }
                test = database.child('question').child(str(saved_serializer.id)).set(data)
                actual_response = responsegenerator(status=status.HTTP_201_CREATED,results=serializer.data,message="Question Submitted Successfully")
                user = User.objects.get(id=saved_serializer.user.id)
                Analytics.objects.create(user=str(user),api='/ask_questions/')
                return Response(actual_response)
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
            return Response(actual_response)
        except Exception as e:
            print(e)
            pass

@csrf_exempt
@api_view(['POST'])
def listpolls(request):
    data = request.data
    poll_id = data.get('poll')

    if poll_id:
        try:
            poll = Poll.objects.prefetch_related('polloptions_set').get(id=poll_id)
            serializer = PollSerializer(poll)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Poll.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Poll not found')
            return Response(actual_response)
    else:
        auditorium = data.get('auditorium')
        polls = Poll.objects.filter(auditorium=auditorium).prefetch_related('polloptions_set')
        serializer = PollSerializer(polls, many=True)
        actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
        return Response(actual_response)
@csrf_exempt
@api_view(['POST'])
def listquestions(request):
    data = request.data
    question_id = data.get('question')

    if question_id:
        try:
            question = Question.objects.get(id=int(question_id))
            serializer = QuestionSerializer(question,many=False)
            actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
            return Response(actual_response)
        except Question.DoesNotExist:
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message='Question not found')
            return Response(actual_response)

    auditorium = data.get('auditorium')
    # questions_audi = Question.objects.filter(auditorium=auditorium).select_related('user')
    questions_audi = Question.objects.filter(auditorium=auditorium)
    serializer = QuestionSerializer(questions_audi,many=True)
    actual_response = responsegenerator(status=status.HTTP_200_OK,results=serializer.data)
    return Response(actual_response)
@csrf_exempt
@api_view(['POST'])
# @permission_classes([IsAuthenticated])
def submitpoll(request):
    data = request.data
    serializer = PollAnswerSerializer(data=data)

    if serializer.is_valid():
        user = serializer.validated_data['user']
        poll = serializer.validated_data['poll']

        if PollAnswer.objects.filter(user=user, poll=poll).exists():
            actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,message="You have already submitted this poll")
            return Response(actual_response)
        saved_serializer = serializer.save()
        actual_response = responsegenerator(status=status.HTTP_201_CREATED,results=serializer.data,message="Poll Submitted Successfully")
        user = User.objects.get(id=saved_serializer.user.id)
        Analytics.objects.create(user=str(user),api='/submitpoll/')
        return Response(actual_response)
    actual_response = responsegenerator(status=status.HTTP_400_BAD_REQUEST,errors=serializer.errors)
    return Response(actual_response)
