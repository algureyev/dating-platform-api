from django.contrib import admin
from .models import UserInteraction, Match, DateInvitation


@admin.register(UserInteraction)
class UserInteractionAdmin(admin.ModelAdmin):
    list_display = ('from_user', 'to_user', 'action', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('from_user__email', 'to_user__email')
    readonly_fields = ('created_at',)


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ('user1', 'user2', 'created_at', 'is_active')
    list_filter = ('is_active', 'created_at')
    search_fields = ('user1__email', 'user2__email')


@admin.register(DateInvitation)
class DateInvitationAdmin(admin.ModelAdmin):
    list_display = ('match', 'invited_by', 'status', 'proposed_date', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('match__user1__email', 'match__user2__email', 'invited_by__email')