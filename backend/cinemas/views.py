from django.db.models import Exists, OuterRef, Q
from django.http import JsonResponse
from collections import defaultdict
from datetime import date
from django.utils import timezone

from .models import Movie, Showtime

# München includes the nearby cinemas in Germering and Neufahrn.
_MUNICH_AREA = ["Munich", "München", "Muenchen", "Germering", "Neufahrn"]

_CITY_ALIASES = {
    "münchen": _MUNICH_AREA,
    "munich": _MUNICH_AREA,
    "muenchen": _MUNICH_AREA,
    "hamburg": ["Hamburg"],
    "frankfurt": ["Frankfurt", "Frankfurt am Main"],
    "berlin": ["Berlin"],
    "stuttgart": ["Stuttgart"],
    "bonn": ["Bonn"],
    "düsseldorf": ["Düsseldorf", "Duesseldorf", "Dusseldorf"],
    "dusseldorf": ["Düsseldorf", "Duesseldorf", "Dusseldorf"],
}


def _city_q(city_param, prefix):
    if not city_param or not str(city_param).strip():
        return None

    raw = str(city_param).strip()
    key = raw.lower()
    names = _CITY_ALIASES.get(key, [raw])

    q = Q()
    for name in names:
        q |= Q(**{f"{prefix}__city__iexact": name})

    return q


def _parse_date_param(value):
    if not value or not str(value).strip():
        return None
    try:
        return date.fromisoformat(str(value).strip())
    except ValueError:
        return None


def movie_list(request):
    city = (request.GET.get("city") or "").strip()

    if request.GET.get("upcoming") == "1":
        now = timezone.localtime()
        upcoming_showtimes = Showtime.objects.filter(
            Q(date__gt=now.date()) | Q(date=now.date(), start_time__gte=now.time()),
            movie=OuterRef("pk"),
        )
        city_filter = _city_q(city, prefix="theater")
        if city_filter is not None:
            upcoming_showtimes = upcoming_showtimes.filter(city_filter)
        movies = Movie.objects.filter(Exists(upcoming_showtimes)).order_by("title")
    elif city:
        cq = _city_q(city, prefix="theaters")
        showtime_cq = _city_q(city, prefix="showtime__theater")

        if cq is not None and showtime_cq is not None:
            movies = Movie.objects.filter(cq | showtime_cq).distinct().order_by("title")
        else:
            movies = Movie.objects.none()
    else:
        movies = Movie.objects.all().order_by("title")

    data = []
    for m in movies:
        data.append({
            "id": m.id,
            "slug": m.slug,
            "title": m.title,
            "poster_url": m.poster_url,
            "rating": float(m.rating) if m.rating else None,
            "age_group": m.age_group,
            "genres": m.genres or "",
            "release_date": m.release_date,
        })

    return JsonResponse(data, safe=False)


def movie_detail(request, movie_title):
    city = (request.GET.get("city") or "").strip()
    filter_date = _parse_date_param(request.GET.get("date"))

    movie = Movie.objects.get(slug=movie_title)

    today = timezone.localdate()

    showtimes = Showtime.objects.filter(movie=movie).select_related(
        "theater", "screen"
    ).prefetch_related("formats").order_by(
        "date", "start_time", "theater__name"
    )

    showtimes = showtimes.filter(date__gte=today)
    cq = _city_q(city, prefix="theater")
    if cq is not None:
        showtimes = showtimes.filter(cq)
    if filter_date:
        showtimes = showtimes.filter(date=filter_date)

    grouped_by_date = defaultdict(lambda: defaultdict(list))

    for s in showtimes:
        theater_key = f"{s.theater.name} ({s.theater.city})"
        date_key = s.date.isoformat()

        grouped_by_date[date_key][theater_key].append({
            "date": s.date.isoformat(),
            "start_time": s.start_time.strftime("%H:%M"),
            "end_time": s.end_time.strftime("%H:%M") if s.end_time else None,
            "isOriginalVersion": s.original_version,
            "screen": s.screen.name,
            "price": float(s.price),
            "formats": [f.name for f in s.formats.all()],
            "language": s.language,
            "booking_url": s.booking_link,
            "wheelchair_access": s.wheelchair_accessible,
        })

    showtimes_by_date = [
        {"date": d, "theaters": dict(theaters)}
        for d, theaters in sorted(grouped_by_date.items())
    ]

    data = {
        "id": movie.id,
        "slug": movie.slug,
        "title": movie.title,
        "release_date": movie.release_date,
        "rating": float(movie.rating) if movie.rating else None,
        "age_group": movie.age_group,
        "duration": "%dh %02dm" % divmod(movie.duration, 60),
        "genres": movie.genres,
        "poster_url": movie.poster_url,
        "trailer_url": movie.trailer_url,
        "synopsis": movie.synopsis,
        "showtimes_by_date": showtimes_by_date,
    }

    return JsonResponse(data)
