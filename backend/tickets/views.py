from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q, Count
from django.utils import timezone
from datetime import timedelta
import json
import requests
from django.conf import settings

from .models import Ticket
from .serializers import TicketSerializer, ClassifyRequestSerializer


@api_view(['GET', 'POST'])
def ticket_list(request):

    if request.method == 'GET':
        tickets = Ticket.objects.all()

        category = request.query_params.get('category')
        if category:
            tickets = tickets.filter(category=category)

        priority = request.query_params.get('priority')
        if priority:
            tickets = tickets.filter(priority=priority)

        status_param = request.query_params.get('status')
        if status_param:
            tickets = tickets.filter(status=status_param)

        search = request.query_params.get('search')
        if search:
            tickets = tickets.filter(
                Q(title__icontains=search) | 
                Q(description__icontains=search)
            )

        tickets = tickets.order_by('-created_at')
        serializer = TicketSerializer(tickets, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = TicketSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PATCH'])
def ticket_detail(request, pk):

    try:
        ticket = Ticket.objects.get(pk=pk)
    except Ticket.DoesNotExist:
        return Response({'error': 'Ticket not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = TicketSerializer(ticket)
        return Response(serializer.data)

    elif request.method == 'PATCH':
        serializer = TicketSerializer(ticket, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def ticket_stats(request):

    now = timezone.now()
    thirty_days_ago = now - timedelta(days=30)
    recent_tickets = Ticket.objects.filter(created_at__gte=thirty_days_ago)

    total_tickets = Ticket.objects.count()
    open_tickets = Ticket.objects.filter(status='open').count()

    if recent_tickets.exists():
        recent_count = recent_tickets.count()
        avg_per_day = round(recent_count / 30, 1)
    else:
        avg_per_day = 0

    priority_breakdown = Ticket.objects.values('priority').annotate(
        count=Count('priority')
    )

    priority_dict = {}
    for item in priority_breakdown:
        priority_dict[item['priority']] = item['count']

    for p in ['low', 'medium', 'high', 'critical']:
        if p not in priority_dict:
            priority_dict[p] = 0

    category_breakdown = Ticket.objects.values('category').annotate(
        count=Count('category')
    )

    category_dict = {}
    for item in category_breakdown:
        category_dict[item['category']] = item['count']

    for c in ['billing', 'technical', 'account', 'general']:
        if c not in category_dict:
            category_dict[c] = 0

    return Response({
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'avg_tickets_per_day': avg_per_day,
        'priority_breakdown': priority_dict,
        'category_breakdown': category_dict,
    })



@api_view(['POST'])
def classify_ticket(request):

    serializer = ClassifyRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    description = serializer.validated_data['description']

    if not settings.LLM_API_KEY:
        return Response({
            'suggested_category': 'general',
            'suggested_priority': 'medium',
        })

    try:
        headers = {
            "Authorization": f"Bearer {settings.LLM_API_KEY}",
            "Content-Type": "application/json"
        }

        prompt = f"""
You are a support ticket classifier.

Classify this ticket into:
Categories: billing, technical, account, general
Priorities: low, medium, high, critical

Description:
{description}

Return ONLY JSON:
{{"category":"technical","priority":"high"}}
"""

        payload = {
            "model": "gpt-3.5-turbo",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3
        }

        response = requests.post(
            settings.LLM_API_URL,
            headers=headers,
            json=payload,
            timeout=5
        )

        result = response.json()
        content = result["choices"][0]["message"]["content"]

        parsed = json.loads(content)

        category = parsed.get("category", "general").lower()
        priority = parsed.get("priority", "medium").lower()

        valid_categories = ['billing', 'technical', 'account', 'general']
        valid_priorities = ['low', 'medium', 'high', 'critical']

        if category not in valid_categories:
            category = "general"
        if priority not in valid_priorities:
            priority = "medium"

        return Response({
            "suggested_category": category,
            "suggested_priority": priority,
        })

    except Exception:
        # graceful failure
        return Response({
            'suggested_category': 'general',
            'suggested_priority': 'medium',
        })
