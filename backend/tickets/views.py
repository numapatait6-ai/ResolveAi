"""
View functions handle HTTP requests and return responses
"""
import json
import requests
from datetime import datetime, timedelta
from django.db.models import Count, Q, Avg
from django.utils import timezone
from django.db import connection
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Ticket
from .serializers import TicketSerializer, ClassifyRequestSerializer, ClassifyResponseSerializer
from django.conf import settings

@api_view(['GET', 'POST'])
def ticket_list(request):
    """
    Handle GET (list tickets) and POST (create new ticket) requests
    """
    if request.method == 'GET':
        # Start with all tickets
        tickets = Ticket.objects.all()
        
        # Apply filters if they are provided in the request
        category = request.query_params.get('category')
        if category:
            tickets = tickets.filter(category=category)
        
        priority = request.query_params.get('priority')
        if priority:
            tickets = tickets.filter(priority=priority)
        
        status_param = request.query_params.get('status')
        if status_param:
            tickets = tickets.filter(status=status_param)
        
        # Search in title and description
        search = request.query_params.get('search')
        if search:
            tickets = tickets.filter(
                Q(title__icontains=search) | 
                Q(description__icontains=search)
            )
        
        # Order by newest first (already default in model but being explicit)
        tickets = tickets.order_by('-created_at')
        
        # Convert to JSON and return
        serializer = TicketSerializer(tickets, many=True)
        return Response(serializer.data)
    
    elif request.method == 'POST':
        # Create new ticket
        serializer = TicketSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PATCH'])
def ticket_detail(request, pk):
    """
    Handle GET (retrieve) and PATCH (partial update) for a single ticket
    """
    try:
        # Try to find the ticket
        ticket = Ticket.objects.get(pk=pk)
    except Ticket.DoesNotExist:
        return Response({'error': 'Ticket not found'}, status=status.HTTP_404_NOT_FOUND)
    
    if request.method == 'GET':
        # Return the ticket details
        serializer = TicketSerializer(ticket)
        return Response(serializer.data)
    
    elif request.method == 'PATCH':
        # Partially update the ticket
        serializer = TicketSerializer(ticket, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def ticket_stats(request):
    """
    Get aggregated statistics about tickets
    IMPORTANT: Using database-level aggregation (not Python loops)
    This is a key requirement!
    """
    
    # Get current time for date calculations
    now = timezone.now()
    
    # Calculate date 30 days ago for average calculation
    thirty_days_ago = now - timedelta(days=30)
    
    # Get tickets from last 30 days for average calculation
    recent_tickets = Ticket.objects.filter(created_at__gte=thirty_days_ago)
    
    # Calculate total number of tickets (using database COUNT)
    total_tickets = Ticket.objects.count()
    
    # Calculate number of open tickets (using database COUNT with filter)
    open_tickets = Ticket.objects.filter(status='open').count()
    
    # Calculate average tickets per day over last 30 days
    # Using database aggregation to count tickets per day
    if recent_tickets.exists():
        # Get count of tickets in last 30 days
        recent_count = recent_tickets.count()
        # Calculate average per day
        avg_per_day = round(recent_count / 30, 1)
    else:
        avg_per_day = 0
    
    # Get priority breakdown using database GROUP BY
    # This is database-level aggregation - no Python loops!
    priority_breakdown = Ticket.objects.values('priority').annotate(
        count=Count('priority')
    ).order_by()
    
    # Convert to dictionary format
    priority_dict = {}
    for item in priority_breakdown:
        priority_dict[item['priority']] = item['count']
    
    # Ensure all priorities are present (even if zero)
    for priority in ['low', 'medium', 'high', 'critical']:
        if priority not in priority_dict:
            priority_dict[priority] = 0
    
    # Get category breakdown using database GROUP BY
    # Again using database aggregation, not Python loops!
    category_breakdown = Ticket.objects.values('category').annotate(
        count=Count('category')
    ).order_by()
    
    # Convert to dictionary format
    category_dict = {}
    for item in category_breakdown:
        category_dict[item['category']] = item['count']
    
    # Ensure all categories are present (even if zero)
    for category in ['billing', 'technical', 'account', 'general']:
        if category not in category_dict:
            category_dict[category] = 0
    
    # Return all stats in the required format
    return Response({
        'total_tickets': total_tickets,
        'open_tickets': open_tickets,
        'avg_tickets_per_day': avg_per_day,
        'priority_breakdown': priority_dict,
        'category_breakdown': category_dict,
    })


@api_view(['POST'])
def classify_ticket(request):
    """
    Use LLM to suggest category and priority based on description
    This is the special feature of our app!
    """
    
    # Validate the request data
    serializer = ClassifyRequestSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    description = serializer.validated_data['description']
    
    # Check if LLM API key is configured
    if not settings.LLM_API_KEY:
        # Return default suggestions if no API key
        print("Warning: No LLM API key configured")
        return Response({
            'suggested_category': 'general',
            'suggested_priority': 'medium',
        })
    
    try:
        # Call OpenAI API (using GPT-3.5-turbo for cost efficiency)
        headers = {
            'Authorization': f'Bearer {settings.LLM_API_KEY}',
            'Content-Type': 'application/json',
        }
        
        # Simple prompt for the LLM
        # I chose OpenAI because it's easy to use and has good documentation
        prompt = f"""Given this support ticket description, suggest a category and priority.
        
Description: "{description}"

Categories: billing, technical, account, general
Priorities: low, medium, high, critical

Return your response in JSON format like this:
{{"category": "technical", "priority": "high"}}

Only return the JSON, no other text."""

        data = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {'role': 'system', 'content': 'You are a helpful support ticket classifier.'},
                {'role': 'user', 'content': prompt}
            ],
            'temperature': 0.3,  # Lower temperature for more consistent results
            'max_tokens': 50,
        }
        
        # Make the API request with timeout
        response = requests.post(settings.LLM_API_URL, headers=headers, json=data, timeout=5)
        response.raise_for_status()
        
        # Parse the response
        result = response.json()
        llm_response = result['choices'][0]['message']['content']
        
        # Try to extract JSON from the response
        try:
            # Find JSON in the response (in case there's extra text)
            start_idx = llm_response.find('{')
            end_idx = llm_response.rfind('}') + 1
            if start_idx != -1 and end_idx != 0:
                json_str = llm_response[start_idx:end_idx]
                suggestions = json.loads(json_str)
            else:
                # If no JSON found, try to parse the whole response
                suggestions = json.loads(llm_response)
            
            # Extract category and priority
            category = suggestions.get('category', 'general').lower()
            priority = suggestions.get('priority', 'medium').lower()
            
            # Validate that the suggestions are valid choices
            valid_categories = ['billing', 'technical', 'account', 'general']
            valid_priorities = ['low', 'medium', 'high', 'critical']
            
            if category not in valid_categories:
                category = 'general'
            if priority not in valid_priorities:
                priority = 'medium'
            
            return Response({
                'suggested_category': category,
                'suggested_priority': priority,
            })
            
        except (json.JSONDecodeError, ValueError, KeyError) as e:
            # If parsing fails, return defaults
            print(f"Error parsing LLM response: {e}")
            print(f"Raw response: {llm_response}")
            return Response({
                'suggested_category': 'general',
                'suggested_priority': 'medium',
            })
            
    except requests.exceptions.Timeout:
        # Handle timeout gracefully
        print("LLM API timeout")
        return Response({
            'suggested_category': 'general',
            'suggested_priority': 'medium',
        })
        
    except requests.exceptions.RequestException as e:
        # Handle other request errors
        print(f"LLM API error: {e}")
        return Response({
            'suggested_category': 'general',
            'suggested_priority': 'medium',
        })
        
    except Exception as e:
        # Handle any other unexpected errors
        print(f"Unexpected error in classify: {e}")
        return Response({
            'suggested_category': 'general',
            'suggested_priority': 'medium',
        })