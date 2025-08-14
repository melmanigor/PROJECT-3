from rest_framework import serializers

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(min_length=1, write_only=True)


class LoginResponseSerializer(serializers.Serializer):
    detail = serializers.CharField()
    email = serializers.EmailField()
    isAdmin = serializers.BooleanField()


class VacationsStatsSerializer(serializers.Serializer):
    pastVacations = serializers.IntegerField(min_value=0)
    ongoingVacations = serializers.IntegerField(min_value=0)
    futureVacations = serializers.IntegerField(min_value=0)


class UsersTotalSerializer(serializers.Serializer):
    totalUsers = serializers.IntegerField(min_value=0)


class LikesTotalSerializer(serializers.Serializer):
    totalLikes = serializers.IntegerField(min_value=0)


class LikeDistributionItemSerializer(serializers.Serializer):
    destination = serializers.CharField()
    likes = serializers.IntegerField(min_value=0)
