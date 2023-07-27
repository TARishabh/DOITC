from models_app.models import User,Question,Answer,Poll
from rest_framework.decorators import api_view,action
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from models_app.serializers import LoginSerializer,RegistrationSerializer,QuestionSerializer,PollSerializer
from rest_framework.permissions import AllowAny
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework import viewsets
import pdb
from DOITC.settings import password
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
        phone_number = data.get('phone_number')
        try:
            user = User.objects.get(phone_number=str(phone_number))
            print(user)
            print(user.email)
            # pdb.set_trace()
            auth = authenticate(phone_number=phone_number,password=password)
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

    def create(self, request, *args, **kwargs):
        data = request.data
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
        user_id = data.get('user_id')
        text = data.get('text')
        auditorium = data.get('auditorium')

        serializer = QuestionSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response({"results":"Question Submitted Successfully"},status=status.HTTP_201_CREATED)
        return Response({"results":"Something Went Wrong"},status=status.HTTP_400_BAD_REQUEST)

# class PollViewSet(viewsets.ModelViewSet):
#     queryset = Poll.objects.select_related('user').all()
#     serializer_class = PollSerializer

#     @action(detail=False,methods=['POST'],url_path='list polls')
@api_view(['POST'])
def listpolls(request):
    data = request.data
    user = data.get('user_id')
    phone_number = data.get('phone_number')
    auditorium = data.get('auditorium')
    poll_id = data.get('poll_id',None)

    if poll_id:
        try:
            poll = Poll.objects.prefetch_related('polloptions_set').get(id=poll_id)
            serializer = PollSerializer(poll)
            return Response(serializer.data)
        except Poll.DoesNotExist:
            return Response({'error': 'Poll not found'}, status=status.HTTP_400_BAD_REQUEST)
    else:
        polls = Poll.objects.filter(auditorium=auditorium).prefetch_related('polloptions_set')
        serializer = PollSerializer(polls, many=True)
        return Response(serializer.data)
    
@api_view(['POST'])
def listquestions(request):
    data = request.data
    user = data.get('user_id')
    auditorium = data.get('auditorium')
    question_id = data.get('question_id')

    if question_id:
        try:
            # question = Question.objects.select_related('user').get(id=int(question_id))
            question = Question.objects.get(id=int(question_id))
            serializer = QuestionSerializer(question,many=False)
            return Response(serializer.data)
        except Question.DoesNotExist:
            return Response({'error': 'Poll not found'}, status=status.HTTP_400_BAD_REQUEST)

    # questions_audi = Question.objects.filter(auditorium=auditorium).select_related('user')
    questions_audi = Question.objects.filter(auditorium=auditorium)
    serializer = QuestionSerializer(questions_audi,many=True)
    return Response(serializer.data)


