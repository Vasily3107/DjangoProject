from django.shortcuts import render, redirect

import requests
from main.config import API

from main.forms import LogInForm, RegisterForm, TournamentForm, TournamentCreateForm
from main.models import TournamentModel, RegistrationModel

def __get_user_name(request):
    return request.session.get('username')

def __get_user_id(request):
    return request.session.get('user_id')

def __get_user_role(request):
    return request.session.get('role')

def __get_user_email(request):
    return request.session.get('email')

def __get_token(request):
    return request.session.get('token')

def __get_token_header(request):
    return {'Authorization': f'Bearer {__get_token(request)}'}

def __on_token_expired(request):
    request.session.flush()
    return render(request, 'main/login.html', {'form': LogInForm(), 'error': 'Token expired. Please log in again.'})

def home(request):
    return render(request, 'main/index.html', {'username': __get_user_name(request), 'role':__get_user_role(request)})



def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            
            res = requests.post(API+'/auth/register', {
                'username': form.data['username'],
                'email': form.data['email'],
                'password': form.data['password'],
            })
            body = res.json()

            if not res.ok:
                return render(request, 'main/register.html', {'form': form, 'error': body['detail']})

            request.session['user_id'] = body['id']
            request.session['username'] = body['username']
            request.session['email'] = body['email']
            request.session['role'] = body['role']

            res = requests.post(API+'/auth/login', {
                'username': form.data['username'],
                'password': form.data['password'],
            })
            body = res.json()

            if not res.ok:
                request.session['user_id'] = None
                request.session['username'] = None
                request.session['email'] = None
                request.session['role'] = None
                return render(request, 'main/register.html', {'form': form, 'error': 'Registration successful but Log In request failed. Please try logging in again.'})

            request.session['token'] = body['access_token']

            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'main/register.html', {'form': form})

def login(request):
    if request.method == 'POST':
        form = LogInForm(request.POST)
        if form.is_valid():
            
            res = requests.post(API+'/auth/login', {
                'username': form.data['username'],
                'password': form.data['password'],
            })
            body = res.json()

            if not res.ok:
                return render(request, 'main/login.html', {'form': form, 'error': body['detail']})

            request.session['token'] = body['access_token']

            res = requests.get(API+'/auth/me', headers=__get_token_header(request))
            if res.status_code == 401 and not __get_token(request):
                request.session.flush()
                return render(request, 'main/login.html', {'form': LogInForm(), 'error': 'Token expired. Please log in again.'})
            body = res.json()

            if not res.ok:
                request.session['token'] = None
                return render(request, 'main/login.html', {'form': form, 'error': body['detail']})

            request.session['user_id'] = body['id']
            request.session['username'] = body['username']
            request.session['email'] = body['email']
            request.session['role'] = body['role']

            return redirect('home')
    else:
        form = LogInForm()
    return render(request, 'main/login.html', {'form': form})

def log_out(request):
    request.session.flush()
    return render(request, 'main/index.html', {'role':__get_user_role(request)})



def tournaments(request):
    res = requests.get(API+'/tournaments')
    tournaments = []
    if res.ok:
        tournaments = [TournamentModel(**i) for i in res.json()]
    return render(request, 'main/tournaments.html', {'items': tournaments, 'username': __get_user_name(request), 'role': __get_user_role(request)})

def edit_tournament(request, id):
    if request.method == 'POST':
        form = TournamentForm(request.POST)
        if form.is_valid():
            update = {}

            if form.data['title']: update['title'] = form.data['title']
            if form.data['game']: update['game'] = form.data['game']
            if form.data['description']: update['description'] = form.data['description']
            if form.data['capacity']: update['capacity'] = form.data['capacity']
            if form.data['starts_at']: update['starts_at'] = form.data['starts_at']

            if not len(update): render(request, 'main/edit_tournament.html', {'form': form, 'error': 'No input'})
            
            res = requests.put(API+f'/tournaments/{id}', json=update, headers=__get_token_header(request))
            body = res.json()
            if res.status_code == 401 and not __get_token(request):
                request.session.flush()
                return render(request, 'main/login.html', {'form': LogInForm(), 'error': 'Token expired. Please log in again.'})
            if not res.ok:
                return render(request, 'main/edit_tournament.html', {'form': form, 'error': body['detail']})
            res = requests.get(API+'/tournaments')
            tournaments = []
            if res.ok:
                tournaments = [TournamentModel(**i) for i in res.json()]
            return render(request, 'main/tournaments.html', {'items': tournaments, 'username': __get_user_name(request), 'role': __get_user_role(request)})
    else:
        form = TournamentForm()
    return render(request, 'main/edit_tournament.html', {'form': form})

def del_tournament(request, id):
    res = requests.delete(API+f'/tournaments/{id}', headers=__get_token_header(request))
    if res.status_code == 401 and not __get_token(request):
        request.session.flush()
        return render(request, 'main/login.html', {'form': LogInForm(), 'error': 'Token expired. Please log in again.'})
    res = requests.get(API+'/tournaments')
    tournaments = []
    if res.ok:
        tournaments = [TournamentModel(**i) for i in res.json()]
    return render(request, 'main/tournaments.html', {'items': tournaments, 'username': __get_user_name(request), 'role': __get_user_role(request)})

def add_tournament(request):
    if request.method == 'POST':
        form = TournamentCreateForm(request.POST)
        if form.is_valid():
            
            res = requests.post(API+'/tournaments', json={
                'title': form.data['title'],
                'game': form.data['game'],
                'description': form.data['description'],
                'capacity': form.data['capacity'],
                'starts_at': form.data['starts_at']
            }, headers=__get_token_header(request))

            if res.status_code == 401 and not __get_token(request):
                request.session.flush()
                return render(request, 'main/login.html', {'form': LogInForm(), 'error': 'Token expired. Please log in again.'})

            if not res.ok:
                return render(request, 'main/add_tournament.html', {'form': form, 'error': res.json()['detail'], 'username':__get_user_name(request)})

            return redirect('add_tournament')
    else:
        form = TournamentCreateForm()
    return render(request, 'main/add_tournament.html', {'form': form, 'username':__get_user_name(request)})




def reg_tournament(request, id):
    res = requests.post(API+f'/tournaments/{id}/registration', headers=__get_token_header(request))
    if res.status_code == 401 and not __get_token(request): return __on_token_expired(request)
    res = requests.get(API+'/tournaments')
    tournaments = []
    if res.ok:
        tournaments = [TournamentModel(**i) for i in res.json()]
    return render(request, 'main/tournaments.html', {'items': tournaments, 'username': __get_user_name(request), 'role': __get_user_role(request)})

def cancel_reg_tournament(request, id):
    res = requests.patch(API+f'/registrations/{id}/cancel', headers=__get_token_header(request))
    if res.status_code == 401 and not __get_token(request):
        request.session.flush()
        return render(request, 'main/login.html', {'form': LogInForm(), 'error': 'Token expired. Please log in again.'})
    res = requests.get(API+'/tournaments')
    tournaments = []
    if res.ok:
        tournaments = [TournamentModel(**i) for i in res.json()]
    return redirect('profile')

class RegDesplay:
    def __init__(self, id, name, status):
        self.id = id
        self.name = name
        self.status = status

def profile(request):
    id = __get_user_id(request)
    name = __get_user_name(request)
    email = __get_user_email(request)

    res = requests.get(API+'/registrations/me', headers=__get_token_header(request))

    if not res.ok:
        return redirect('home')

    items = []
    regs = [RegistrationModel(**i) for i in res.json()]

    for i in regs:
        res = requests.get(API+'/tournaments/'+str(i.tournament_id))
        t = TournamentModel(**res.json())
        items.append(RegDesplay(i.id, t.title, i.status))

    return render(request, 'main/profile.html', {'items':items, 'username':name, 'email':email, 'role':__get_user_role(request)})