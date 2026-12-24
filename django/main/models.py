from django.db import models
from django.core.validators import MinLengthValidator, MinValueValidator
from django.utils.translation import gettext_lazy as enum_text


class LogInModel(models.Model):
    username = models.CharField(max_length=100, validators=[MinLengthValidator(2)])
    password = models.CharField(max_length=100, validators=[MinLengthValidator(2)])

class RegisterModel(models.Model):
    username = models.CharField(max_length=100, validators=[MinLengthValidator(2)])
    email = models.CharField(max_length=100, validators=[MinLengthValidator(2)])
    password = models.CharField(max_length=100, validators=[MinLengthValidator(2)])

class UserModel(models.Model):
    class Role(models.TextChoices):
        USER = 'USER', enum_text('USER')
        ADMIN = 'ADMIN', enum_text('ADMIN')

    username = models.CharField()
    email = models.CharField()
    role = models.CharField(choices=Role)


class TournamentModel(models.Model):
    id = models.IntegerField(primary_key=True)
    title = models.CharField(validators=[MinLengthValidator(2)],)
    game = models.CharField(validators=[MinLengthValidator(2)],)
    description = models.CharField(validators=[MinLengthValidator(2)],)
    capacity = models.IntegerField(validators=[MinValueValidator(2)],)
    free_slots = models.IntegerField(null=True, blank=True)
    starts_at = models.DateTimeField()

class TournamentFormModel(models.Model):
    title = models.CharField(validators=[MinLengthValidator(2)], null=True, blank=True)
    game = models.CharField(validators=[MinLengthValidator(2)], null=True, blank=True)
    description = models.CharField(validators=[MinLengthValidator(2)], null=True, blank=True)
    capacity = models.IntegerField(validators=[MinValueValidator(2)], null=True, blank=True)
    starts_at = models.DateTimeField(null=True, blank=True)


class RegistrationModel(models.Model):
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', enum_text('ACTIVE')
        CANCELLED = 'CANCELLED', enum_text('CANCELLED')

    id = models.IntegerField(primary_key=True)
    user_id = models.IntegerField()
    tournament_id = models.IntegerField()
    status = models.CharField(choices=Status)
    created_at = models.DateTimeField()


