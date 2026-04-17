from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(default=timezone.now, editable=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Supporter(TimeStampedModel):
    class Interest(models.TextChoices):
        UPDATES = "updates", "Get campaign updates"
        MOBILIZE = "mobilize", "Mobilize voters"
        VOLUNTEER = "volunteer", "Volunteer"
        DONATE = "donate", "Donate"

    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    location = models.CharField(max_length=120, help_text="Village/estate within Gachui/Ruthimitu Ward (or nearby).")
    interest = models.CharField(max_length=20, choices=Interest.choices, default=Interest.UPDATES)

    def __str__(self) -> str:
        return f"{self.full_name} ({self.phone})"


class Volunteer(TimeStampedModel):
    class Availability(models.TextChoices):
        WEEKDAYS = "weekdays", "Weekdays"
        WEEKENDS = "weekends", "Weekends"
        ANYTIME = "anytime", "Anytime"
        LIMITED = "limited", "Limited (please specify in notes)"

    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    location = models.CharField(max_length=120)
    skills = models.CharField(max_length=200, help_text="E.g. mobilization, youth outreach, social media, logistics.")
    availability = models.CharField(max_length=20, choices=Availability.choices, default=Availability.WEEKENDS)
    notes = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.full_name} ({self.location})"


class Achievement(TimeStampedModel):
    class Category(models.TextChoices):
        INFRASTRUCTURE = "infrastructure", "Infrastructure"
        EDUCATION = "education", "Education"
        YOUTH = "youth", "Youth & Sports"
        WATER = "water", "Water & Sanitation"

    category = models.CharField(max_length=20, choices=Category.choices)
    title = models.CharField(max_length=140)
    description = models.TextField()
    image = models.ImageField(upload_to="achievements/", blank=True, null=True)

    def __str__(self) -> str:
        return f"{self.get_category_display()}: {self.title}"


class BlogPost(TimeStampedModel):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    excerpt = models.CharField(max_length=260)
    content = models.TextField()
    cover_image = models.ImageField(upload_to="blog/", blank=True, null=True)
    is_published = models.BooleanField(default=True)
    published_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "post"
            candidate = base
            i = 2
            while BlogPost.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{i}"
                i += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return self.title


class Event(TimeStampedModel):
    title = models.CharField(max_length=180)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    description = models.TextField()
    venue = models.CharField(max_length=160)
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField(blank=True, null=True)
    cover_image = models.ImageField(upload_to="events/", blank=True, null=True)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["start_datetime"]

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)[:200] or "event"
            candidate = base
            i = 2
            while Event.objects.filter(slug=candidate).exclude(pk=self.pk).exists():
                candidate = f"{base}-{i}"
                i += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.title} @ {self.venue}"


class RSVP(TimeStampedModel):
    event = models.ForeignKey(Event, on_delete=models.CASCADE, related_name="rsvps")
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    guests = models.PositiveIntegerField(default=1)
    message = models.CharField(max_length=220, blank=True)

    def __str__(self) -> str:
        return f"RSVP {self.full_name} -> {self.event.title}"


class GalleryItem(TimeStampedModel):
    class MediaType(models.TextChoices):
        IMAGE = "image", "Image"
        VIDEO = "video", "Video"

    class Category(models.TextChoices):
        CAMPAIGN = "campaign", "Campaign trail"
        COMMUNITY = "community", "Community"
        INFRA = "infrastructure", "Infrastructure"
        YOUTH = "youth", "Youth"

    title = models.CharField(max_length=140)
    category = models.CharField(max_length=30, choices=Category.choices, default=Category.CAMPAIGN)
    media_type = models.CharField(max_length=10, choices=MediaType.choices, default=MediaType.IMAGE)
    image = models.ImageField(upload_to="gallery/", blank=True, null=True)
    video_url = models.URLField(blank=True)
    is_featured = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.title


class ContactMessage(TimeStampedModel):
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    subject = models.CharField(max_length=160)
    message = models.TextField()

    def __str__(self) -> str:
        return f"{self.full_name}: {self.subject}"


class PollQuestion(TimeStampedModel):
    question = models.CharField(max_length=220)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.question


class PollChoice(TimeStampedModel):
    question = models.ForeignKey(PollQuestion, on_delete=models.CASCADE, related_name="choices")
    choice_text = models.CharField(max_length=140)
    votes = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = [("question", "choice_text")]

    def __str__(self) -> str:
        return f"{self.question.question} -> {self.choice_text}"


class Donation(TimeStampedModel):
    full_name = models.CharField(max_length=120, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    amount = models.PositiveIntegerField(blank=True, null=True)
    reference = models.CharField(max_length=60, blank=True, help_text="Optional M-Pesa transaction code or reference.")
    status = models.CharField(max_length=30, blank=True, help_text="Optional for simulated STK push / pledges.")

    def __str__(self) -> str:
        label = self.full_name or self.phone or "Donation"
        amt = f" KES {self.amount}" if self.amount else ""
        return f"{label}{amt}"

# Create your models here.
