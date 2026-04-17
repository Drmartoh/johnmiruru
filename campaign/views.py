from django.contrib import messages
from django.db.models import F, Q
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ContactForm, DonationPledgeForm, RSVPForm, SupporterForm, VolunteerForm
from .models import Achievement, BlogPost, Event, GalleryItem, PollChoice, PollQuestion


def _campaign_stats():
    # These are campaign-style "headline stats" (can be edited later or made dynamic).
    return [
        {"label": "Community meetings held", "value": 48},
        {"label": "Youth groups engaged", "value": 21},
        {"label": "Water points supported", "value": 12},
        {"label": "Education drives", "value": 9},
    ]


def homepage(request: HttpRequest) -> HttpResponse:
    latest_posts = BlogPost.objects.filter(is_published=True).order_by("-published_at")[:3]
    next_event = (
        Event.objects.filter(is_published=True, start_datetime__gte=timezone.now())
        .order_by("start_datetime")
        .first()
    )
    poll = PollQuestion.objects.filter(is_active=True).order_by("-created_at").first()
    gallery_featured = GalleryItem.objects.filter(is_featured=True).order_by("-created_at")[:6]

    return render(
        request,
        "campaign/home.html",
        {
            "latest_posts": latest_posts,
            "next_event": next_event,
            "poll": poll,
            "stats": _campaign_stats(),
            "gallery_featured": gallery_featured,
        },
    )


def about(request: HttpRequest) -> HttpResponse:
    return render(request, "campaign/about.html")


def achievements(request: HttpRequest) -> HttpResponse:
    items = Achievement.objects.all().order_by("category", "-created_at")
    grouped = {}
    for a in items:
        grouped.setdefault(a.get_category_display(), []).append(a)
    return render(request, "campaign/achievements.html", {"grouped": grouped})


def manifesto(request: HttpRequest) -> HttpResponse:
    return render(request, "campaign/manifesto.html")


def blog_list(request: HttpRequest) -> HttpResponse:
    q = (request.GET.get("q") or "").strip()
    posts = BlogPost.objects.filter(is_published=True)
    if q:
        posts = posts.filter(Q(title__icontains=q) | Q(excerpt__icontains=q) | Q(content__icontains=q))
    posts = posts.order_by("-published_at")
    return render(request, "campaign/blog_list.html", {"posts": posts, "q": q})


def blog_detail(request: HttpRequest, slug: str) -> HttpResponse:
    post = get_object_or_404(BlogPost, slug=slug, is_published=True)
    related = BlogPost.objects.filter(is_published=True).exclude(pk=post.pk).order_by("-published_at")[:3]
    return render(request, "campaign/blog_detail.html", {"post": post, "related": related})


def events_list(request: HttpRequest) -> HttpResponse:
    now = timezone.now()
    upcoming = Event.objects.filter(is_published=True, start_datetime__gte=now).order_by("start_datetime")
    past = Event.objects.filter(is_published=True, start_datetime__lt=now).order_by("-start_datetime")[:10]
    return render(request, "campaign/events_list.html", {"upcoming": upcoming, "past": past})


def event_detail(request: HttpRequest, slug: str) -> HttpResponse:
    event = get_object_or_404(Event, slug=slug, is_published=True)
    form = RSVPForm()
    return render(request, "campaign/event_detail.html", {"event": event, "form": form})


def event_rsvp(request: HttpRequest, slug: str) -> HttpResponse:
    event = get_object_or_404(Event, slug=slug, is_published=True)
    if request.method != "POST":
        raise Http404()
    form = RSVPForm(request.POST)
    if form.is_valid():
        rsvp = form.save(commit=False)
        rsvp.event = event
        rsvp.save()
        messages.success(request, "RSVP received. Asante! We’ll send details via SMS.")
        return redirect("event_detail", slug=event.slug)

    messages.error(request, "Please correct the highlighted fields and try again.")
    return render(request, "campaign/event_detail.html", {"event": event, "form": form})


def get_involved(request: HttpRequest) -> HttpResponse:
    supporter_form = SupporterForm(prefix="supporter")
    volunteer_form = VolunteerForm(prefix="volunteer")

    if request.method == "POST":
        form_type = request.POST.get("form_type")
        if form_type == "supporter":
            supporter_form = SupporterForm(request.POST, prefix="supporter")
            if supporter_form.is_valid():
                supporter_form.save()
                messages.success(request, "Thanks for joining the movement. Karibu team Miruru!")
                return redirect("get_involved")
            messages.error(request, "Please review the supporter form and try again.")
        elif form_type == "volunteer":
            volunteer_form = VolunteerForm(request.POST, prefix="volunteer")
            if volunteer_form.is_valid():
                volunteer_form.save()
                messages.success(request, "Volunteer details received. We’ll reach out with next steps.")
                return redirect("get_involved")
            messages.error(request, "Please review the volunteer form and try again.")

    return render(
        request,
        "campaign/get_involved.html",
        {"supporter_form": supporter_form, "volunteer_form": volunteer_form},
    )


def donations(request: HttpRequest) -> HttpResponse:
    form = DonationPledgeForm()
    if request.method == "POST":
        form = DonationPledgeForm(request.POST)
        if form.is_valid():
            donation = form.save(commit=False)
            donation.status = "Pledge received (simulation)"
            donation.save()
            messages.success(
                request,
                "Pledge received. For real contributions, please use the M-Pesa Paybill/Till details below.",
            )
            return redirect("donations")
        messages.error(request, "Please correct the fields and try again.")

    return render(request, "campaign/donations.html", {"form": form})


def gallery(request: HttpRequest) -> HttpResponse:
    category = (request.GET.get("category") or "").strip()
    items = GalleryItem.objects.all().order_by("-created_at")
    if category:
        items = items.filter(category=category)
    categories = GalleryItem.Category.choices
    return render(request, "campaign/gallery.html", {"items": items, "category": category, "categories": categories})


def contact(request: HttpRequest) -> HttpResponse:
    form = ContactForm()
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Message received. We’ll get back to you shortly.")
            return redirect("contact")
        messages.error(request, "Please correct the fields and try again.")
    return render(request, "campaign/contact.html", {"form": form})


@require_POST
def poll_vote(request: HttpRequest) -> HttpResponse:
    choice_id = request.POST.get("choice_id")
    if not choice_id:
        messages.error(request, "Please choose an option to vote.")
        return redirect("home")

    choice = get_object_or_404(PollChoice, pk=choice_id, question__is_active=True)
    PollChoice.objects.filter(pk=choice.pk).update(votes=F("votes") + 1)
    messages.success(request, "Thanks for voting. Your voice matters!")
    return redirect("home")
