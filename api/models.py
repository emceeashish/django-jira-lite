from django.db import models

class Tenant(models.Model):
    name = models.CharField(max_length=120, unique=True, db_index=True)
    api_key = models.CharField(max_length=64, unique=True, db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.name}'

class Project(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='projects',
                               null=True, blank=True)  # DB allows null; API will forbid
    key = models.CharField(max_length=20)
    name = models.CharField(max_length=200)
    lead = models.CharField(max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('tenant', 'key')]  # keys unique per-tenant
        indexes = [
            models.Index(fields=['tenant', 'key']),
            models.Index(fields=['tenant', 'updated_at']),
        ]

    def __str__(self):
        return f'{self.key} - {self.name}'

class Issue(models.Model):
    class Status(models.TextChoices):
        TODO = 'TODO', 'TODO'
        IN_PROGRESS = 'IN_PROGRESS', 'IN_PROGRESS'
        DONE = 'DONE', 'DONE'

    class Priority(models.TextChoices):
        LOW = 'LOW', 'LOW'
        MEDIUM = 'MEDIUM', 'MEDIUM'
        HIGH = 'HIGH', 'HIGH'

    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='issues',
                               null=True, blank=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='issues',
                                null=True, blank=True)
    summary = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.TODO)
    priority = models.CharField(max_length=6, choices=Priority.choices, default=Priority.MEDIUM)
    assignee = models.CharField(max_length=100, blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['tenant']),
            models.Index(fields=['tenant', 'project']),
            models.Index(fields=['tenant', 'status']),
            models.Index(fields=['tenant', 'created_at']),
        ]

    def __str__(self):
        return f'#{self.pk} {self.summary[:30]}'

class IssueHistory(models.Model):
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='history')
    field = models.CharField(max_length=50)  # e.g., 'status'
    old = models.CharField(max_length=50, blank=True, null=True)
    new = models.CharField(max_length=50)
    actor = models.CharField(max_length=150, blank=True, null=True)
    ts = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-ts']
        indexes = [models.Index(fields=['issue', 'ts'])]

    def __str__(self):
        return f'Issue#{self.issue_id} {self.field}: {self.old} -> {self.new}'

class Comment(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.CASCADE, related_name='comments',
                               null=True, blank=True)
    issue = models.ForeignKey(Issue, on_delete=models.CASCADE, related_name='comments')
    author = models.CharField(max_length=150, blank=True, null=True)
    body = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['tenant', 'issue', 'created_at']),
        ]

    def __str__(self):
        return f'Comment#{self.pk} on Issue#{self.issue_id}'
