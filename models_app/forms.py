from django import forms
from models_app.models import Poll,Answer,Question,PollAnswer
import pdb
class PollForm(forms.ModelForm):
    class Meta:
        model = Poll
        exclude = ()  # Include all fields except the 'user' field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].widget = forms.HiddenInput()  # Hide the user field
        if not self.instance.pk:  # Check if it's a new Poll instance
            self.fields['user'].initial = self.current_user_id

    @property
    def current_user_id(self):
        # Access the currently logged-in user and return its id
        return self.current_user.pk

    @property
    def current_user(self):
        # Access the currently logged-in user and return it
        return self.request.user
    

class AnswerForm(forms.ModelForm):
    class Meta:
        model = Answer
        exclude = ()  # Include all fields except the 'user' field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].widget = forms.HiddenInput()  # Hide the user field
        if not self.instance.pk:  # Check if it's a new Poll instance
            self.fields['user'].initial = self.current_user_id

    @property
    def current_user_id(self):
        # Access the currently logged-in user and return its id
        return self.current_user.pk

    @property
    def current_user(self):
        # Access the currently logged-in user and return it
        return self.request.user
    
class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        exclude = ()  # Include all fields except the 'user' field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].widget = forms.HiddenInput()  # Hide the user field
        if not self.instance.pk:  # Check if it's a new Poll instance
            self.fields['user'].initial = self.current_user_id

    @property
    def current_user_id(self):
        # Access the currently logged-in user and return its id
        return self.current_user.pk

    @property
    def current_user(self):
        # Access the currently logged-in user and return it
        return self.request.user
    


class PollAnswerForm(forms.ModelForm):
    class Meta:
        model = PollAnswer
        exclude = ()  # Include all fields except the 'user' field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].widget = forms.HiddenInput()  # Hide the user field
        if not self.instance.pk:  # Check if it's a new Poll instance
            self.fields['user'].initial = self.current_user_id

    @property
    def current_user_id(self):
        # Access the currently logged-in user and return its id
        return self.current_user.pk

    @property
    def current_user(self):
        # Access the currently logged-in user and return it
        return self.request.user


class QuestionAnswerForm(forms.ModelForm):
    class Meta:
        model = Answer
        exclude = ()  # Include all fields except the 'user' field

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['user'].widget = forms.HiddenInput()  # Hide the user field
        if not self.instance.pk:  # Check if it's a new Poll instance
            self.fields['user'].initial = self.current_user_id

    @property
    def current_user_id(self):
        # Access the currently logged-in user and return its id
        return self.current_user.pk

    @property
    def current_user(self):
        # Access the currently logged-in user and return it
        return self.request.user