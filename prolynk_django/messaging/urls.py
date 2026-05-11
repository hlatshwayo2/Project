from django.urls import path
from .views import conversation_list, conversation_detail, get_messages, send_message

app_name = 'messaging'

urlpatterns = [
    path('', conversation_list, name='conversation_list'),
    path('conversation/<int:other_user_id>/', conversation_detail, name='conversation'),
    path('api/messages/<int:other_user_id>/', get_messages, name='get_messages'),
    path('send/', send_message, name='send_message'),
]