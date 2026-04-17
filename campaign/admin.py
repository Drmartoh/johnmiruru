from django.contrib import admin
from django.http import HttpResponse

from .models import (
    Achievement,
    BlogPost,
    ContactMessage,
    Donation,
    Event,
    GalleryItem,
    PollChoice,
    PollQuestion,
    RSVP,
    Supporter,
    Volunteer,
)


def export_as_csv(modeladmin, request, queryset):
    meta = modeladmin.model._meta
    field_names = [f.name for f in meta.fields]

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{meta.model_name}.csv"'

    import csv

    writer = csv.writer(response)
    writer.writerow(field_names)
    for obj in queryset:
        writer.writerow([getattr(obj, f) for f in field_names])
    return response


export_as_csv.short_description = "Export selected as CSV"


@admin.register(Supporter)
class SupporterAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "location", "interest", "created_at")
    search_fields = ("full_name", "phone", "location")
    list_filter = ("interest", "created_at")
    actions = [export_as_csv]


@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "location", "skills", "availability", "created_at")
    search_fields = ("full_name", "phone", "location", "skills")
    list_filter = ("availability", "created_at")


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "is_published", "published_at")
    search_fields = ("title", "excerpt", "content")
    list_filter = ("is_published", "published_at")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "venue", "start_datetime", "is_published")
    search_fields = ("title", "venue", "description")
    list_filter = ("is_published", "start_datetime")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(RSVP)
class RSVPAdmin(admin.ModelAdmin):
    list_display = ("event", "full_name", "phone", "guests", "created_at")
    search_fields = ("full_name", "phone", "email", "event__title")
    list_filter = ("created_at",)


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("category", "title", "created_at")
    search_fields = ("title", "description")
    list_filter = ("category",)


@admin.register(GalleryItem)
class GalleryItemAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "media_type", "is_featured", "created_at")
    search_fields = ("title", "video_url")
    list_filter = ("category", "media_type", "is_featured")


class PollChoiceInline(admin.TabularInline):
    model = PollChoice
    extra = 2


@admin.register(PollQuestion)
class PollQuestionAdmin(admin.ModelAdmin):
    list_display = ("question", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    inlines = [PollChoiceInline]


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "subject", "created_at")
    search_fields = ("full_name", "phone", "email", "subject", "message")
    list_filter = ("created_at",)


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "amount", "reference", "status", "created_at")
    search_fields = ("full_name", "phone", "reference", "status")
    list_filter = ("created_at", "status")

