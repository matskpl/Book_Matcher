from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.core.exceptions import ValidationError
from django.utils import timezone
# Create your models here.
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    bio = models.TextField(blank=True)
    
    def __str__(self):
        return self.user.username
    
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)
class BookSwipe(models.Model):
    SWIPE_CHOICES = [
        ('like', 'Like'),
        ('dislike', 'Dislike'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='swipes')
    book = models.ForeignKey('books.Book', on_delete=models.CASCADE)
    book_owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='book_owner_swipes', null=True, blank=True)
    swipe_type = models.CharField(max_length=10, choices=SWIPE_CHOICES)
    swiped_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.user.username} {self.swipe_type}d {self.book.title}"
class ChatMessage(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages')
    message = models.TextField(max_length=1000)
    timestamp = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['timestamp']
    def __str__(self):
        return f"{self.sender.username} -> {self.receiver.username}: {self.message[:50]}"

class Friendship(models.Model):
    from_user = models.ForeignKey(User, related_name='friend_requests_sent', on_delete=models.CASCADE)
    to_user = models.ForeignKey(User, related_name='friend_requests_received', on_delete=models.CASCADE)
    accepted = models.BooleanField(default=False)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('from_user', 'to_user')

def get_friendship_status(a, b):
    sent = Friendship.objects.filter(from_user=a, to_user=b).first()
    received = Friendship.objects.filter(from_user=b, to_user=a).first()

    if (sent and sent.accepted) or (received and received.accepted):
        return "friends"
    if sent:
        return "sent"
    if received:
        return "received"
    return "none"

class Report(models.Model):
    USER = 'user'
    BOOK = 'book'
    REPORT_TYPE_CHOICES = [
        (USER, 'User'),
        (BOOK, 'Book'),
    ]
    report_type = models.CharField(max_length=10, choices=REPORT_TYPE_CHOICES, default=USER)
    reporting_user = models.ForeignKey(User, related_name='reports_made', on_delete=models.CASCADE)
    reported_user = models.ForeignKey(User, related_name='reports_received', on_delete=models.CASCADE, null=True, blank=True)
    reported_book = models.ForeignKey('books.Book', null=True, blank=True, on_delete=models.SET_NULL)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    resolved_by = models.ForeignKey(User, null=True, blank=True, related_name='reports_resolved', on_delete=models.SET_NULL)
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Report {self.id}: {self.reporting_user.username} -> {self.reported_user.username}"
class Punishment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='punishments')
    punished_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_punishments')
    reason = models.TextField()
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    lifted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='lifted_punishments')
    lifted_at = models.DateTimeField(null=True, blank=True)
    def __str__(self):
        return f"Kara dla {self.user.username} do {self.end_date}"

    @property
    def is_expired(self):
        return timezone.now() > self.end_date


class UserBlock(models.Model):
    blocker = models.ForeignKey(User, related_name='blocking', on_delete=models.CASCADE, verbose_name="Blokujący")
    blocked = models.ForeignKey(User, related_name='blocked_by', on_delete=models.CASCADE, verbose_name="Zablokowany")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('blocker', 'blocked')  
        verbose_name = "Blokada użytkownika"
        verbose_name_plural = "Blokady użytkowników"

    def clean(self):
        if self.blocker == self.blocked:
            raise ValidationError("Nie możesz zablokować samego siebie.")

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.blocker} zablokował {self.blocked}"

    
