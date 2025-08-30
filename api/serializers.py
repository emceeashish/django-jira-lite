from rest_framework import serializers
from .models import Tenant, Project, Issue, IssueHistory, Comment

class TenantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tenant
        fields = ['id', 'name', 'api_key', 'created_at']
        read_only_fields = ['id', 'created_at']

class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Project
        fields = ['id', 'key', 'name', 'lead', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

class IssueSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(queryset=Project.objects.all(), required=True)

    class Meta:
        model = Issue
        fields = [
            'id', 'project', 'summary', 'description',
            'status', 'priority', 'assignee',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']

    def update(self, instance, validated_data):
        # status must be changed via /transition
        if 'status' in validated_data and validated_data['status'] != instance.status:
            raise serializers.ValidationError({'status': 'Use /issues/{id}/transition to change status.'})
        return super().update(instance, validated_data)

class IssueHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = IssueHistory
        fields = ['id', 'field', 'old', 'new', 'actor', 'ts']
        read_only_fields = fields

class CommentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ['id', 'author', 'body', 'created_at']
        read_only_fields = ['id', 'created_at']

    def validate_body(self, v):
        if not v or not v.strip():
            raise serializers.ValidationError("Body can't be empty.")
        return v
