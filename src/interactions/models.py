from django.db import models
from django.conf import settings


class UserInteraction(models.Model):
    ACTION_CHOICES = [
        ('like', 'Лайк'),
        ('dislike', 'Дизлайк'),
        ('view', 'Просмотр'),
    ]

    from_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_interactions',
        verbose_name='От пользователя'
    )
    to_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='received_interactions',
        verbose_name='К пользователю'
    )
    action = models.CharField(max_length=10, choices=ACTION_CHOICES, verbose_name='Действие')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата действия')

    class Meta:
        verbose_name = 'Взаимодействие'
        verbose_name_plural = 'Взаимодействия'
        unique_together = ['from_user', 'to_user', 'action']
        indexes = [
            models.Index(fields=['from_user', 'action']),
            models.Index(fields=['to_user', 'action']),
        ]

    def __str__(self):
        return f"{self.from_user} -> {self.to_user} ({self.action})"


class Match(models.Model):
    user1 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='matches_as_user1',
        verbose_name='Пользователь 1'
    )
    user2 = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='matches_as_user2',
        verbose_name='Пользователь 2'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата мэтча')
    is_active = models.BooleanField(default=True, verbose_name='Активный мэтч')

    class Meta:
        verbose_name = 'Совпадение'
        verbose_name_plural = 'Совпадения'
        unique_together = ['user1', 'user2']

    def __str__(self):
        return f"Совпадение: {self.user1} & {self.user2}"


class DateInvitation(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Ожидание'),
        ('accepted', 'Принято'),
        ('rejected', 'Отклонено'),
    ]

    match = models.ForeignKey(
        Match,
        on_delete=models.CASCADE,
        related_name='date_invitations',
        verbose_name='Совпадение'
    )
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_invitations',
        verbose_name='Пригласил'
    )
    message = models.TextField(blank=True, verbose_name='Сообщение приглашения')
    proposed_date = models.DateTimeField(null=True, blank=True, verbose_name='Предложенная дата')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')

    class Meta:
        verbose_name = 'Приглашение на свидание'
        verbose_name_plural = 'Приглашения на свидания'

    def __str__(self):
        return f"Приглашение от {self.invited_by} в совпадении {self.match}"