from rest_framework import viewsets, filters
from rest_framework.decorators import api_view, action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
import django_filters

from .models import Issue, Project
from .serializers import IssueSerializer, ProjectSerializer

@api_view(["GET"])
def health(request):
    return Response({"status": "ok"})

# Filters for Issue list
class IssueFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name='status', lookup_expr='exact')
    priority = django_filters.CharFilter(field_name='priority', lookup_expr='exact')
    assignee = django_filters.CharFilter(field_name='assignee', lookup_expr='iexact')
    project = django_filters.NumberFilter(field_name='project_id', lookup_expr='exact')
    created_from = django_filters.IsoDateTimeFilter(field_name='created_at', lookup_expr='gte')
    created_to   = django_filters.IsoDateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Issue
        fields = ['status', 'priority', 'assignee', 'project', 'created_from', 'created_to']

class IssueViewSet(viewsets.ModelViewSet):
    queryset = Issue.objects.all().select_related('project')
    serializer_class = IssueSerializer
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_class = IssueFilter
    ordering_fields = ['updated_at', 'created_at', 'priority', 'status']
    ordering = ['-updated_at']

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['updated_at', 'created_at', 'key', 'name']
    ordering = ['-updated_at']

    @action(detail=True, methods=['get'])
    def issues(self, request, pk=None):
        # /projects/{id}/issues/?status=...&priority=... etc.
        base_qs = Issue.objects.filter(project_id=pk).select_related('project')
        f = IssueFilter(request.GET, queryset=base_qs)
        page = self.paginate_queryset(f.qs)
        if page is not None:
            ser = IssueSerializer(page, many=True)
            return self.get_paginated_response(ser.data)
        ser = IssueSerializer(f.qs, many=True)
        return Response(ser.data)
