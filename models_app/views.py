from models_app.models import User,Question,Answer,Poll,PollAnswer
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
import pdb
import pyrebase
from DOITC.settings import password
from DOITC.settings import apiKey,authDomain,projectId,storageBucket,messagingSenderId,appId,measurementId,databaseURL

# Create your views here.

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

def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


class LoginUser(APIView):
    def post(self,request):
        data = request.data
        phone_number = data.get('phone_number')
        try:
            user = User.objects.get(phone_number=str(phone_number))
            print(user)
            print(user.email)
            # pdb.set_trace()
            # auth = authenticate(phone_number=phone_number,password=password)
            # print(auth)
            # if auth is None:
                # return Response(    
                    # {"results":"Please Check Email, Username or Password."},
                    # status=status.HTTP_400_BAD_REQUEST
                # )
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

    def create(self, request, *args, **kwargs):
        data = request.data
        if data.get('organisation_type') == 'Startup' and data.get('qratenumber') == None:
            return Response({"result":"StartUps Must Give QrateNumbers"})
        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return_serializer = RegistrationSerializer(user)

        return Response({
            "status":True,
            "results":"User Registered Successfully",
            "data":return_serializer.data
        },status=status.HTTP_201_CREATED)


class QuestionViewSet(viewsets.ModelViewSet):
    queryset = Question.objects.all()
    serializer_class = QuestionSerializer

    def create(self, request, *args, **kwargs):
        data = request.data
        if data.get('audio') == None and data.get('text') == None:
            return Response({"results":"This Field is Required"},status=status.HTTP_400_BAD_REQUEST)
        serializer = QuestionSerializer(data=data)
        if serializer.is_valid():
            saved_serializer = serializer.save()
            print(saved_serializer.id)
            question_with_related_objects = Question.objects.get(id=saved_serializer.id)

            data = {
                'id': question_with_related_objects.id,
                'user': question_with_related_objects.user.id,
                'email':question_with_related_objects.user.email,
                'text': question_with_related_objects.text,
                'auditorium':question_with_related_objects.auditorium,
            }
            test = database.child('question').child(str(saved_serializer.id)).set(data)
            return Response({"results":"Question Submitted Successfully","data":serializer.data},status=status.HTTP_201_CREATED)
        return Response({"results":"Something Went Wrong"},status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def listpolls(request):
    data = request.data
    poll_id = data.get('poll')

    if poll_id:
        try:
            poll = Poll.objects.prefetch_related('polloptions_set').get(id=poll_id)
            serializer = PollSerializer(poll)
            return Response(serializer.data)
        except Poll.DoesNotExist:
            return Response({'error': 'Poll not found'}, status=status.HTTP_400_BAD_REQUEST)
    else:
        auditorium = data.get('auditorium')
        polls = Poll.objects.filter(auditorium=auditorium).prefetch_related('polloptions_set')
        serializer = PollSerializer(polls, many=True)
        return Response(serializer.data)

@api_view(['POST'])
def listquestions(request):
    data = request.data
    question_id = data.get('question')

    if question_id:
        try:
            question = Question.objects.get(id=int(question_id))
            serializer = QuestionSerializer(question,many=False)
            return Response(serializer.data)
        except Question.DoesNotExist:
            return Response({'error': 'Poll not found'}, status=status.HTTP_400_BAD_REQUEST)

    auditorium = data.get('auditorium')
    # questions_audi = Question.objects.filter(auditorium=auditorium).select_related('user')
    questions_audi = Question.objects.filter(auditorium=auditorium)
    serializer = QuestionSerializer(questions_audi,many=True)
    return Response(serializer.data)

@api_view(['POST'])
def submitpoll(request):
    data = request.data
    serializer = PollAnswerSerializer(data=data)

    if serializer.is_valid():
        user = serializer.validated_data['user']
        poll = serializer.validated_data['poll']

        if PollAnswer.objects.filter(user=user, poll=poll).exists():
            return Response({"error": "You have already submitted this poll"}, status=status.HTTP_400_BAD_REQUEST)

        serializer.save()
        return Response({"message": "Poll Submitted Successfully", "results": serializer.data}, status=status.HTTP_201_CREATED)

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
