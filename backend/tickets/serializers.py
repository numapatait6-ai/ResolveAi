"""
Serializers convert complex data types to/from JSON
"""
from rest_framework import serializers
from .models import Ticket

class TicketSerializer(serializers.ModelSerializer):
    """
    Serializer for Ticket model - handles validation and conversion
    """
    
    class Meta:
        model = Ticket
        fields = '__all__'  # Include all model fields
        read_only_fields = ['created_at'] 
    
    def validate_title(self, value):
        """
        Custom validation for title field
        """
        if len(value.strip()) < 5:
            raise serializers.ValidationError("Title must be at least 5 characters long")
        return value.strip()
    
    def validate_description(self, value):
        """
        Custom validation for description field
        """
        if len(value.strip()) < 10:
            raise serializers.ValidationError("Description must be at least 10 characters long")
        return value.strip()


class ClassifyRequestSerializer(serializers.Serializer):
    """
    Serializer for the classify endpoint request
    """
    description = serializers.CharField(required=True, min_length=10)
    
    
class ClassifyResponseSerializer(serializers.Serializer):
    """
    Serializer for the classify endpoint response
    """
    suggested_category = serializers.ChoiceField(choices=Ticket.CATEGORY_CHOICES)
    suggested_priority = serializers.ChoiceField(choices=Ticket.PRIORITY_CHOICES)