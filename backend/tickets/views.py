from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Q
from .models import Ticket
from .serializers import TicketSerializer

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
