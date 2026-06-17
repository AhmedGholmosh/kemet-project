from rest_framework import serializers


class RatingSerializer(serializers.Serializer):
    """Validates the rating value submitted by the user."""
    rating = serializers.IntegerField(min_value=1, max_value=5)
