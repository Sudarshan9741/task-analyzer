from django.db import models


class Task(models.Model):
    title = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.PositiveIntegerField(default=0)
    importance = models.PositiveIntegerField(default=1)
    dependencies = models.ManyToManyField("self", symmetrical=False, blank=True)

    def __str__(self):
        return self.title

