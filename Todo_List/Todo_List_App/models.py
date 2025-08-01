from django.contrib.auth.models import AbstractUser , User
from django.db import models
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
import os
from django.utils.deconstruct import deconstructible
from .utils import resize_image
from cryptography.fernet import Fernet

def get_fernet_key():
    return settings.FERNET_KEY

fernet = Fernet(get_fernet_key())

class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)
    firstName = models.CharField(max_length=30, default='Name1')
    lastName = models.CharField(max_length=30, default='Name2')
    phone = models.CharField(max_length=15, default='0123456789')
    address = models.CharField(max_length=180, default='Earth')
    email_verified = models.BooleanField(default=False)
    encrypted_id = models.CharField(max_length=256, blank=True, editable=False, unique=True)
    
    def save(self, *args, **kwargs):
        if self.pk is None and not self.encrypted_id:
            super().save(*args, **kwargs)
            self.encrypted_id = fernet.encrypt(str(self.id).encode()).decode()
            super().save(update_fields=['encrypted_id'])
        else:
            super().save(*args, **kwargs)
    
    def __str__(self):
        return self.username
    
    @staticmethod
    def encrypt_id(user_id):
        return fernet.encrypt(str(user_id).encode()).decode()
    
    @staticmethod
    def decrypt_id(encrypted_id):
        return int(fernet.decrypt(encrypted_id.encode()).decode())
    
class PasswordResetRequest(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    reset_link_used = models.BooleanField(default=False)
    reset_link_expiry = models.DateTimeField(null=True, blank=True)
    reset_link_generated_at = models.DateTimeField(null=True, blank=True)

    email_verification_limit = models.PositiveIntegerField(default=5) 
    email_verification_timestamp = models.DateTimeField(null=True, blank=True)

    @staticmethod
    def email_verification_limit_reached(user, limit, duration):
        time_threshold = timezone.now() - timedelta(minutes=duration)
        recent_verifications = PasswordResetRequest.objects.filter(
            user=user,
            email_verification_timestamp__gt=time_threshold
        )
        if recent_verifications.count() >= limit:
            first_verification_time = recent_verifications.earliest('email_verification_timestamp').email_verification_timestamp
            remaining_time = duration - int((timezone.now() - first_verification_time).total_seconds() // 60)
            return True, remaining_time
        return False, None
    
    @staticmethod
    def request_limit_reached(user, limit, duration):
        user_id = CustomUser.decrypt_id(user.encrypted_id)
        time_threshold = timezone.now() - timedelta(minutes=duration)
        recent_requests = PasswordResetRequest.objects.filter(user_id=user_id, timestamp__gt=time_threshold)
        if recent_requests.count() >= limit:
            first_request_time = recent_requests.earliest('timestamp').timestamp
            remaining_time = duration - int((timezone.now() - first_request_time).total_seconds() // 60)
            return True, remaining_time
        return False, None

    def save(self, *args, **kwargs):
        if not self.reset_link_expiry:
            self.reset_link_expiry = timezone.now() + timedelta(minutes=20)
        super().save(*args, **kwargs)


class Task(models.Model):
    HIGH = 'High'
    MEDIUM = 'Medium'
    LOW = 'Low'
    PENDING = 'Pending'
    COMPLETED = 'Completed'
    OVERDUE = 'Overdue'
    IN_PROGRESS = 'In Progress'
    
    IMPORTANCE_CHOICES = [
        (HIGH, 'High'),
        (MEDIUM, 'Medium'),
        (LOW, 'Low'),
    ]
    STATUS_CHOICES = [
        (PENDING, 'Pending'),
        (IN_PROGRESS, 'In Progress'),
        (COMPLETED, 'Completed'),
        (OVERDUE, 'Overdue'),
    ]
    
    taskTitle = models.CharField(max_length=200)
    description = models.TextField(null=True, blank=True, max_length=1000)
    category = models.ForeignKey('Category', related_name='tasks', on_delete=models.CASCADE, null=True)
    dueDate = models.DateTimeField(db_column='duedate')
    completedDate = models.DateTimeField(null=True, blank=True)
    createdDate = models.DateTimeField(default=timezone.now)
    updatedDate = models.DateTimeField(auto_now=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    important = models.CharField(
        max_length=6,
        choices=IMPORTANCE_CHOICES,
        default=LOW,
    )
    status = models.CharField(
        max_length=11,
        choices=STATUS_CHOICES,
        default=PENDING
    )
    notificationTime = models.IntegerField(default=4)
    sent_reminder = models.BooleanField(default=False)
    emailNotification = models.BooleanField(default=False)
    encrypted_id = models.CharField(max_length=256, blank=True, editable=False, unique=True)
    
    # New enhanced fields
    tags = models.ManyToManyField('Tag', blank=True, related_name='tasks')
    estimated_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Estimated time to complete in hours")
    actual_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, help_text="Actual time spent in hours")
    progress_percentage = models.IntegerField(default=0, help_text="Progress percentage (0-100)")
    is_recurring = models.BooleanField(default=False)
    recurrence_pattern = models.CharField(max_length=20, choices=[
        ('daily', 'Daily'),
        ('weekly', 'Weekly'),
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ], null=True, blank=True)
    parent_task = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='subtasks')
    is_archived = models.BooleanField(default=False)
    notes = models.TextField(blank=True, help_text="Additional notes or comments")
    
    class Meta:
        ordering = ['-important', 'dueDate', '-createdDate']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['dueDate']),
            models.Index(fields=['important']),
        ]

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        
        # Auto-update progress based on status
        if self.status == self.COMPLETED:
            self.progress_percentage = 100
            if not self.completedDate:
                self.completedDate = timezone.now()
        elif self.status == self.IN_PROGRESS and self.progress_percentage == 0:
            self.progress_percentage = 25
        elif self.status == self.PENDING:
            self.progress_percentage = 0
            self.completedDate = None
            
        super().save(*args, **kwargs)
        if is_new:
            self.encrypted_id = fernet.encrypt(str(self.id).encode()).decode()
            super().save(update_fields=['encrypted_id'])

    def __str__(self):
        return self.taskTitle

    @property
    def is_overdue(self):
        return self.dueDate < timezone.now() and self.status != self.COMPLETED

    @property
    def time_remaining(self):
        if self.status == self.COMPLETED:
            return None
        delta = self.dueDate - timezone.now()
        return delta if delta.total_seconds() > 0 else None

    @property
    def completion_rate(self):
        if self.estimated_hours and self.actual_hours:
            return (self.estimated_hours / self.actual_hours) * 100
        return None

    @staticmethod
    def decrypt_id(encrypted_id):
        return int(fernet.decrypt(encrypted_id.encode()).decode())

class Tag(models.Model):
    name = models.CharField(max_length=30)
    color = models.CharField(max_length=7, default='#007bff', help_text="Hex color code")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    created_date = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['name', 'user']
        ordering = ['name']
    
    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField(max_length=50, default='Others')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    description = models.TextField(max_length=200, blank=True)
    color = models.CharField(max_length=7, default='#6c757d', help_text="Hex color code")
    icon = models.CharField(max_length=50, default='fas fa-folder', help_text="FontAwesome icon class")
    created_date = models.DateTimeField(default=timezone.now)
    is_default = models.BooleanField(default=False)
    
    class Meta:
        verbose_name_plural = "Categories"
        unique_together = ['name', 'user']
        ordering = ['name']

    def __str__(self):
        return self.name
    
    def task_count(self):
        return self.tasks.filter(is_archived=False).count()
    
    def completed_task_count(self):
        return self.tasks.filter(status=Task.COMPLETED, is_archived=False).count()
    
    def pending_task_count(self):
        return self.tasks.filter(status__in=[Task.PENDING, Task.IN_PROGRESS], is_archived=False).count()

class CompletedTask(models.Model):
    task = models.OneToOneField(Task, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)

    def __str__(self):
        return self.task.taskTitle

@deconstructible
class PathAndRename:
    def __init__(self, path):
        self.path = path

    def __call__(self, instance, filename):
        ext = filename.split('.')[-1]
        
        username = instance.user.username

        count = instance.profile_picture_change_count
        filename = f'pp_{username}_{count}.{ext}'
        
        return os.path.join(self.path, str(instance.user.id), filename)


class Profile(models.Model):
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('None', 'Rather not say'),
        ('Other', 'Other'),
    ]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    profilePicture = models.ImageField(upload_to=PathAndRename('profile_pictures'), default='default.png')
    profile_picture_change_count = models.PositiveIntegerField(default=0)
    completedTasksCount = models.PositiveIntegerField(default=0)
    enableEmailNotifications = models.BooleanField(default=False)
    bio = models.TextField(max_length=230, blank=True, default='Searching for the meaning of life')
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='None')
    
    def update_completed_tasks_count(self):
        self.completedTasksCount = self.user.task_set.filter(completed=True).count()
        self.save()
    # check if old picture is default or another
    # if another , then it will be remove and add the new picture
    # with a custom file name after resizing using PIL
    def save(self, *args, **kwargs):
        if self.pk:
            old_profile = Profile.objects.get(pk=self.pk)
            if old_profile.profilePicture and old_profile.profilePicture.name != self.profilePicture.name:
                if old_profile.profilePicture.name != 'default.png':
                    old_profile.profilePicture.delete(save=False)
                
                self.profile_picture_change_count += 1
                self.profilePicture = resize_image(self.profilePicture)
        else:
            if self.profilePicture:
                self.profilePicture = resize_image(self.profilePicture)
            
        super().save(*args, **kwargs)

    def __str__(self):
        return self.user.username


class Solve(models.Model):
    username = models.CharField(max_length=100)
    email = models.EmailField()

class Notifications(models.Model):
    NOTIFICATION_TYPES = [
        ('task_due', 'Task Due'),
        ('task_overdue', 'Task Overdue'),
        ('task_completed', 'Task Completed'),
        ('task_assigned', 'Task Assigned'),
        ('reminder', 'Reminder'),
        ('system', 'System'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True)
    name = models.CharField(max_length=200, default='This is a notification')
    message = models.TextField(blank=True)
    notification_type = models.CharField(max_length=20, choices=NOTIFICATION_TYPES, default='system')
    date = models.DateTimeField(default=timezone.now)
    unread = models.BooleanField(default=True)
    notificationsCount = models.PositiveIntegerField(default=0)
    related_task = models.ForeignKey(Task, on_delete=models.CASCADE, null=True, blank=True)
    action_url = models.URLField(blank=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.name

    @classmethod
    def unread_count(cls, user):
        user_id = CustomUser.decrypt_id(user.encrypted_id)
        return cls.objects.filter(user_id=user_id, unread=True).count()

class TaskComment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    comment = models.TextField()
    created_date = models.DateTimeField(default=timezone.now)
    updated_date = models.DateTimeField(auto_now=True)
    is_edited = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_date']
    
    def __str__(self):
        return f"Comment by {self.user.username} on {self.task.taskTitle}"

class TaskAttachment(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='attachments')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    file = models.FileField(upload_to='task_attachments/')
    filename = models.CharField(max_length=255)
    file_size = models.PositiveIntegerField()
    uploaded_date = models.DateTimeField(default=timezone.now)
    description = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return f"{self.filename} - {self.task.taskTitle}"
    
    def save(self, *args, **kwargs):
        if self.file:
            self.filename = self.file.name
            self.file_size = self.file.size
        super().save(*args, **kwargs)

class TaskHistory(models.Model):
    ACTION_CHOICES = [
        ('created', 'Created'),
        ('updated', 'Updated'),
        ('status_changed', 'Status Changed'),
        ('priority_changed', 'Priority Changed'),
        ('assigned', 'Assigned'),
        ('completed', 'Completed'),
        ('deleted', 'Deleted'),
        ('archived', 'Archived'),
    ]
    
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='history')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    description = models.TextField()
    old_value = models.TextField(blank=True)
    new_value = models.TextField(blank=True)
    timestamp = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name_plural = "Task Histories"
    
    def __str__(self):
        return f"{self.action} - {self.task.taskTitle} by {self.user.username}"

class UserAnalytics(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    total_tasks_created = models.PositiveIntegerField(default=0)
    total_tasks_completed = models.PositiveIntegerField(default=0)
    total_hours_logged = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    average_completion_time = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    productivity_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    streak_days = models.PositiveIntegerField(default=0)
    last_activity_date = models.DateTimeField(default=timezone.now)
    preferred_work_hours_start = models.TimeField(null=True, blank=True)
    preferred_work_hours_end = models.TimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Analytics for {self.user.username}"
    
    def update_analytics(self):
        """Update user analytics based on current data"""
        user_tasks = Task.objects.filter(user=self.user)
        completed_tasks = user_tasks.filter(status=Task.COMPLETED)
        
        self.total_tasks_created = user_tasks.count()
        self.total_tasks_completed = completed_tasks.count()
        
        # Calculate total hours logged
        total_hours = completed_tasks.aggregate(
            total=models.Sum('actual_hours')
        )['total'] or 0
        self.total_hours_logged = total_hours
        
        # Calculate productivity score (completion rate * efficiency)
        if self.total_tasks_created > 0:
            completion_rate = (self.total_tasks_completed / self.total_tasks_created) * 100
            # Simple productivity score calculation
            self.productivity_score = min(completion_rate, 100)
        
        self.save()

class Project(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='owned_projects')
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, through='ProjectMembership', related_name='projects')
    created_date = models.DateTimeField(default=timezone.now)
    due_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=[
        ('planning', 'Planning'),
        ('active', 'Active'),
        ('on_hold', 'On Hold'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ], default='planning')
    color = models.CharField(max_length=7, default='#007bff')
    is_archived = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_date']
    
    def __str__(self):
        return self.name
    
    def task_count(self):
        return Task.objects.filter(category__project=self).count()
    
    def completed_task_count(self):
        return Task.objects.filter(category__project=self, status=Task.COMPLETED).count()
    
    def progress_percentage(self):
        total = self.task_count()
        if total == 0:
            return 0
        completed = self.completed_task_count()
        return (completed / total) * 100

class ProjectMembership(models.Model):
    ROLE_CHOICES = [
        ('owner', 'Owner'),
        ('admin', 'Admin'),
        ('member', 'Member'),
        ('viewer', 'Viewer'),
    ]
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='member')
    joined_date = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        unique_together = ['project', 'user']
    
    def __str__(self):
        return f"{self.user.username} - {self.project.name} ({self.role})"

class TaskTemplate(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    task_title_template = models.CharField(max_length=200)
    task_description_template = models.TextField(blank=True)
    default_priority = models.CharField(max_length=6, choices=Task.IMPORTANCE_CHOICES, default=Task.LOW)
    default_category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    estimated_hours = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    default_tags = models.ManyToManyField(Tag, blank=True)
    is_public = models.BooleanField(default=False)
    created_date = models.DateTimeField(default=timezone.now)
    usage_count = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['-usage_count', 'name']
    
    def __str__(self):
        return self.name