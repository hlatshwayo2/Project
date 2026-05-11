import os
import django
from django.test import Client

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'prolynk_project.settings')
django.setup()

client = Client()
response = client.get('/accounts/register/')
print('GET status', response.status_code)
print('fields', list(response.context['form'].fields))
resp = client.post('/accounts/register/', {
    'username': 'employer_test',
    'email': 'emp@example.com',
    'role': 'employer',
    'skills': '',
    'location': 'Cape Town',
    'password1': 'Testpass123',
    'password2': 'Testpass123',
}, follow=True)
print('POST status', resp.status_code)
print('redirect_chain', resp.redirect_chain)
print('has_form', 'form' in resp.context)
print('errors', resp.context['form'].errors if 'form' in resp.context else 'no form')
