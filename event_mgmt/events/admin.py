from django.contrib import admin
from .models import (
    SignupUser, UserProfile, Event, EventRegistration,
    AdminDetails, PaymentDetails, Report
)


@admin.register(SignupUser)
class SignupUserAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'email', 'phone')
    readonly_fields = ('created_at', 'password')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'location', 'is_email_verified', 'created_at')
    list_filter = ('is_email_verified', 'created_at')
    search_fields = ('user__username', 'phone', 'email_token')
    readonly_fields = ('created_at', 'email_token')


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'date', 'location', 'category', 'amount', 'status')
    list_filter = ('category', 'status', 'date')
    search_fields = ('title', 'description', 'location')
    readonly_fields = ('user',)
    fieldsets = (
        ('Basic Info', {
            'fields': ('user', 'title', 'description', 'category')
        }),
        ('Details', {
            'fields': ('date', 'time', 'location', 'amount', 'contractor_number', 'status')
        }),
    )


@admin.register(EventRegistration)
class EventRegistrationAdmin(admin.ModelAdmin):
    list_display = ('user', 'event', 'registered_at', 'payment_status', 'transaction_id')
    list_filter = ('payment_status', 'registered_at')
    search_fields = ('user__username', 'event__title', 'transaction_id')
    readonly_fields = ('registered_at',)
    fieldsets = (
        ('Registration', {
            'fields': ('user', 'event', 'registered_at')
        }),
        ('Payment', {
            'fields': ('payment_status', 'transaction_id', 'payment_date')
        }),
    )


@admin.register(AdminDetails)
class AdminDetailsAdmin(admin.ModelAdmin):
    list_display = ('user', 'email', 'role')
    list_filter = ('role',)
    search_fields = ('user__username', 'email')
    readonly_fields = ('user',)


@admin.register(PaymentDetails)
class PaymentDetailsAdmin(admin.ModelAdmin):
    list_display = ('registration', 'amount', 'payment_mode', 'payment_status', 'payment_date')
    list_filter = ('payment_status', 'payment_mode', 'payment_date')
    search_fields = ('registration__user__username', 'registration__event__title')
    readonly_fields = ('payment_date',)


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'page', 'status', 'created_at', 'updated_at')
    list_filter = ('status', 'created_at')
    search_fields = ('user__username', 'subject', 'message', 'page')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Report Info', {
            'fields': ('user', 'subject', 'page', 'message', 'created_at')
        }),
        ('Admin Response', {
            'fields': ('status', 'admin_response', 'updated_at')
        }),
    )

