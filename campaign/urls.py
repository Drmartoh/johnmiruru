from django.urls import path

from . import views

urlpatterns = [
    path("", views.homepage, name="home"),
    path("about/", views.about, name="about"),
    path("achievements/", views.achievements, name="achievements"),
    path("manifesto/", views.manifesto, name="manifesto"),
    path("blog/", views.blog_list, name="blog_list"),
    path("blog/<slug:slug>/", views.blog_detail, name="blog_detail"),
    path("events/", views.events_list, name="events_list"),
    path("events/<slug:slug>/", views.event_detail, name="event_detail"),
    path("events/<slug:slug>/rsvp/", views.event_rsvp, name="event_rsvp"),
    path("get-involved/", views.get_involved, name="get_involved"),
    path("donations/", views.donations, name="donations"),
    path("gallery/", views.gallery, name="gallery"),
    path("contact/", views.contact, name="contact"),
    path("poll/vote/", views.poll_vote, name="poll_vote"),
]

