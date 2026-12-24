from django import forms

from main.models import LogInModel, RegisterModel, TournamentFormModel, TournamentModel

class LogInForm(forms.ModelForm):
	class Meta:
		model = LogInModel
		fields = [
			'username',
            'password',
			]

class RegisterForm(forms.ModelForm):
	class Meta:
		model = RegisterModel
		fields = [
			'username',
			'email',
            'password',
			]

class TournamentForm(forms.ModelForm):
	class Meta:
		model = TournamentFormModel
		fields = [
			'title',
			'game',
            'description',
            'capacity',
            'starts_at',
			]
		widgets = {
            'starts_at': forms.DateTimeInput(
				attrs={'type': 'datetime-local'},
				format='%Y-%m-%d %H:%M'),
        }

class TournamentCreateForm(forms.ModelForm):
	class Meta:
		model = TournamentModel
		fields = [
			'title',
			'game',
            'description',
            'capacity',
            'starts_at',
			]
		widgets = {
            'starts_at': forms.DateTimeInput(
				attrs={'type': 'datetime-local'},
				format='%Y-%m-%d %H:%M'),
        }