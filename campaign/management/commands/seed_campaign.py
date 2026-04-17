from __future__ import annotations

from datetime import timedelta
from io import BytesIO

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone

from campaign.models import (
    Achievement,
    BlogPost,
    Event,
    GalleryItem,
    PollChoice,
    PollQuestion,
)


def _make_image_bytes(title: str, subtitle: str, width: int = 1400, height: int = 900) -> bytes:
    """
    Generate a lightweight placeholder banner image as PNG bytes.
    No external downloads; safe for PythonAnywhere.
    """
    from PIL import Image, ImageDraw, ImageFont

    bg = Image.new("RGB", (width, height), (11, 18, 32))
    draw = ImageDraw.Draw(bg)

    # Simple "Kenya-inspired" stripes
    stripes = [(193, 18, 31), (246, 196, 69), (11, 143, 77)]
    x = 0
    for color in stripes:
        draw.rectangle([x, 0, x + width // 3, height], fill=color)
        x += width // 3
    draw.rectangle([0, 0, width, height], outline=(255, 255, 255), width=8)

    # Overlay dark tint for readability
    overlay = Image.new("RGBA", (width, height), (11, 18, 32, 170))
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay)
    draw = ImageDraw.Draw(bg)

    try:
        font_title = ImageFont.truetype("arial.ttf", 72)
        font_sub = ImageFont.truetype("arial.ttf", 36)
    except Exception:
        font_title = ImageFont.load_default()
        font_sub = ImageFont.load_default()

    pad = 80
    draw.rounded_rectangle(
        [pad, pad, width - pad, height - pad],
        radius=40,
        outline=(255, 255, 255, 80),
        width=4,
        fill=(0, 0, 0, 60),
    )

    draw.text((pad + 40, pad + 60), title, font=font_title, fill=(255, 255, 255, 235))
    draw.text((pad + 40, pad + 160), subtitle, font=font_sub, fill=(255, 255, 255, 190))
    draw.text(
        (pad + 40, height - pad - 70),
        "John Miruru • MCA Candidate • Gachui/Ruthimitu Ward",
        font=font_sub,
        fill=(255, 255, 255, 160),
    )

    out = BytesIO()
    bg.convert("RGB").save(out, format="PNG", optimize=True)
    return out.getvalue()


class Command(BaseCommand):
    help = "Seed the database with realistic campaign content and placeholder media."

    def handle(self, *args, **options):
        # Poll
        poll, created = PollQuestion.objects.get_or_create(
            question="Which ward priority should be funded first in the next budget?",
            defaults={"is_active": True},
        )
        if created:
            PollChoice.objects.bulk_create(
                [
                    PollChoice(question=poll, choice_text="Water points repair & new supply lines"),
                    PollChoice(question=poll, choice_text="Road grading, culverts & drainage"),
                    PollChoice(question=poll, choice_text="Youth skills & job linkages"),
                    PollChoice(question=poll, choice_text="Bursaries and school support"),
                ]
            )

        # Blog posts
        posts = [
            (
                "Listening session in Ruthimitu: water reliability top concern",
                "Residents highlighted water interruptions and long repair times. We agreed on a ward water-point audit and a local maintenance plan.",
                "Today we held a listening session in Ruthimitu where residents spoke plainly about water reliability. "
                "The biggest issue is not just scarcity—it's downtime when pumps break or pipelines leak.\n\n"
                "Our plan is practical: (1) map every water point and its condition, (2) publish repair timelines, "
                "(3) budget for spare parts, and (4) train local maintenance teams so repairs don’t wait for weeks.\n\n"
                "We will also push for transparent procurement so every pipe and fitting is accounted for.",
            ),
            (
                "Youth forum in Gachui: skills, sports and small business",
                "Young people asked for opportunities that are real—skills training linked to placements, and structured sports programs.",
                "In Gachui we met youth groups and listened to what they want: skills that lead to work, and a ward leadership that supports talent. "
                "We discussed a ward-wide youth database, partnerships with TVETs, and structured sports tournaments.\n\n"
                "We also committed to help organized youth groups understand how to access government funds and markets. "
                "Empowerment is not speeches—it’s connections, training, and follow-through.",
            ),
            (
                "Roads and drainage: preparing before the rainy season",
                "A clear priority map for grading and culverts can reduce emergencies and keep families connected to markets and schools.",
                "When rains come, the same hotspots become impassable. Our approach is to plan early: identify the culverts needed, "
                "fix drainage, and grade priority stretches before the season.\n\n"
                "We will publish a simple work schedule and share progress photos so residents can verify work done. "
                "Good roads are not luxury—they are access to school, hospitals, and income.",
            ),
        ]
        for title, excerpt, content in posts:
            BlogPost.objects.get_or_create(
                title=title,
                defaults={"excerpt": excerpt, "content": content, "is_published": True, "published_at": timezone.now()},
            )

        # Achievements (sample)
        achievements = [
            (
                Achievement.Category.WATER,
                "Repaired community water point committee coordination",
                "Supported coordination between residents and local technicians to reduce downtime and improve maintenance reporting.",
            ),
            (
                Achievement.Category.INFRASTRUCTURE,
                "Culvert advocacy on a key access route",
                "Worked with community leaders to highlight a dangerous crossing and push for proper drainage and culverts.",
            ),
            (
                Achievement.Category.EDUCATION,
                "Bursary awareness drive for parents and students",
                "Organized information sessions to ensure families understand bursary criteria, timelines and required documentation.",
            ),
            (
                Achievement.Category.YOUTH,
                "Youth sports engagement and talent identification",
                "Helped mobilize friendly matches and structured youth engagement to keep young people active and organized.",
            ),
        ]
        for cat, title, desc in achievements:
            a, a_created = Achievement.objects.get_or_create(
                category=cat, title=title, defaults={"description": desc}
            )
            if a_created and not a.image:
                img = _make_image_bytes(title, cat.replace("_", " ").title(), width=1400, height=900)
                a.image.save(f"achievement-{a.pk}.png", ContentFile(img), save=True)

        # Events
        now = timezone.now()
        events = [
            (
                "Ward baraza: roads, drainage and market access",
                "Open discussion on priority road stretches, drainage hotspots and practical timelines before the rains.",
                "Ruthimitu Grounds",
                now + timedelta(days=10, hours=2),
            ),
            (
                "Youth engagement: skills, internships and enterprise",
                "A focused session with youth groups on skills pathways, small business support and organized sports.",
                "Gachui Community Hall",
                now + timedelta(days=18, hours=4),
            ),
        ]
        for title, desc, venue, start_dt in events:
            e, e_created = Event.objects.get_or_create(
                title=title,
                defaults={
                    "description": desc,
                    "venue": venue,
                    "start_datetime": start_dt,
                    "is_published": True,
                },
            )
            if e_created and not e.cover_image:
                img = _make_image_bytes(title, venue, width=1600, height=900)
                e.cover_image.save(f"event-{e.pk}.png", ContentFile(img), save=True)

        # Gallery (sample)
        gallery_samples = [
            ("Community cleanup & drainage checks", GalleryItem.Category.COMMUNITY),
            ("Ward youth sports day", GalleryItem.Category.YOUTH),
            ("Road inspection and priority mapping", GalleryItem.Category.INFRA),
            ("Door-to-door listening session", GalleryItem.Category.CAMPAIGN),
            ("Water point audit with residents", GalleryItem.Category.COMMUNITY),
            ("Market access walk-through", GalleryItem.Category.INFRA),
        ]
        for idx, (title, cat) in enumerate(gallery_samples, start=1):
            g, created = GalleryItem.objects.get_or_create(
                title=title,
                defaults={
                    "category": cat,
                    "media_type": GalleryItem.MediaType.IMAGE,
                    "is_featured": idx <= 6,
                },
            )
            if created and not g.image:
                img = _make_image_bytes(title, cat.replace("_", " ").title(), width=1400, height=900)
                g.image.save(f"gallery-{g.pk}.png", ContentFile(img), save=True)

        self.stdout.write(self.style.SUCCESS("Seed complete. You can now run the server and view the site."))

