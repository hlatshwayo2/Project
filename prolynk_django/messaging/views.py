from django.shortcuts import get_object_or_404, redirect, render
from django.http import JsonResponse
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Max
from accounts.models import User
from .models import Message

# Create your views here.
@login_required
def conversation_list(request):
    # Get all users the current user has messaged with
    sent_to = Message.objects.filter(sender=request.user).values_list('receiver', flat=True).distinct()
    received_from = Message.objects.filter(receiver=request.user).values_list('sender', flat=True).distinct()

    # Combine and get unique user IDs
    user_ids = set(sent_to) | set(received_from)

    conversations = []
    for user_id in user_ids:
        other_user = User.objects.get(id=user_id)

        # Get the last message between these users
        last_message = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=other_user)) |
            (Q(sender=other_user) & Q(receiver=request.user))
        ).order_by('-timestamp').first()

        # Count unread messages from this user
        unread_count = Message.objects.filter(
            sender=other_user,
            receiver=request.user,
            # You might want to add an 'is_read' field to Message model for proper unread tracking
        ).count()

        if last_message:
            conversations.append({
                'other_user': other_user,
                'last_message': last_message.text,
                'timestamp': last_message.timestamp,
                'unread_count': unread_count
            })

    # Sort by most recent message
    conversations.sort(key=lambda x: x['timestamp'], reverse=True)

    return render(request, 'messaging/conversation.html', {
        'conversations': conversations,
        'other_user': None,
        'messages': []
    })

@login_required
def conversation_detail(request, other_user_id):
    other_user = get_object_or_404(User, id=other_user_id)

    # Get all messages between these users
    messages_qs = Message.objects.filter(
        (Q(sender=request.user) & Q(receiver=other_user)) |
        (Q(sender=other_user) & Q(receiver=request.user))
    ).order_by('timestamp')

    # Get conversations for sidebar
    sent_to = Message.objects.filter(sender=request.user).values_list('receiver', flat=True).distinct()
    received_from = Message.objects.filter(receiver=request.user).values_list('sender', flat=True).distinct()
    user_ids = set(sent_to) | set(received_from)

    conversations = []
    for uid in user_ids:
        u = User.objects.get(id=uid)
        last_msg = Message.objects.filter(
            (Q(sender=request.user) & Q(receiver=u)) |
            (Q(sender=u) & Q(receiver=request.user))
        ).order_by('-timestamp').first()

        unread_count = Message.objects.filter(sender=u, receiver=request.user).count()

        if last_msg:
            conversations.append({
                'other_user': u,
                'last_message': last_msg.text,
                'timestamp': last_msg.timestamp,
                'unread_count': unread_count
            })

    conversations.sort(key=lambda x: x['timestamp'], reverse=True)

    return render(request, 'messaging/conversation.html', {
        'conversations': conversations,
        'other_user': other_user,
        'messages': messages_qs
    })

@login_required
def get_messages(request, other_user_id):
    other = get_object_or_404(User, id=other_user_id)
    messages_qs = Message.objects.filter(
        sender__in=[request.user, other],
        receiver__in=[request.user, other]
    ).order_by('timestamp')
    data = [{'text': m.text, 'sender': m.sender.username, 'timestamp': m.timestamp} for m in messages_qs]
    return JsonResponse(data, safe=False)

@login_required
def send_message(request):
    if request.method == 'POST':
        receiver_id = request.POST.get('receiver_id')
        text = request.POST.get('text', '').strip()
        if receiver_id and text:
            Message.objects.create(sender=request.user, receiver_id=receiver_id, text=text)
            messages.success(request, 'Message sent successfully.')
        else:
            messages.error(request, 'Please enter a message before sending.')
    return redirect(request.META.get('HTTP_REFERER', '/'))