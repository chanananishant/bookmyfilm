import json
from datetime import date, datetime, time, timedelta
from unittest.mock import patch

from django.test import RequestFactory, TestCase
from django.utils import timezone
from tablib import Dataset
from .models import Movie, MovieTheater, Screen, Showtime, Theater
from .resources import MovieResource, MovieTheaterResource, ShowtimeResource
from .widgets import TheaterForeignKeyWidget
from .views import movie_detail, movie_list


class TheaterForeignKeyWidgetTests(TestCase):
    def setUp(self):
        self.theater = Theater.objects.create(name="Mathäser", city="Munich")
        self.widget = TheaterForeignKeyWidget()

    def test_clean_resolves_theater_by_name(self):
        self.assertEqual(self.widget.clean("Mathäser"), self.theater)

    def test_clean_still_resolves_theater_by_id(self):
        self.assertEqual(self.widget.clean(str(self.theater.pk)), self.theater)

    def test_import_uses_movie_and_theater_instead_of_excel_id(self):
        movies = [
            Movie.objects.create(title="Film One", duration=120),
            Movie.objects.create(title="Film Two", duration=120),
        ]
        dataset = Dataset(headers=["id", "movie", "theater"])
        for movie in movies:
            dataset.append(["1", movie.title, self.theater.name])

        result = MovieTheaterResource().import_data(
            dataset,
            raise_errors=True,
        )

        self.assertEqual(result.totals["new"], 2)
        self.assertEqual(
            MovieTheater.objects.filter(theater=self.theater).count(),
            2,
        )

    def test_movie_can_be_imported_for_multiple_theaters(self):
        Theater.objects.create(name="Other Cinema", city="Berlin")
        second_theater = Theater.objects.create(
            name="CinemaxX",
            city="München",
        )
        Theater.objects.create(name="Cinemaxx", city="Hamburg")
        movie_title = "Meine Frau, unsere Schwiegertochter und ich"
        movie = Movie.objects.create(title=movie_title, duration=120)
        duplicate_movie = Movie.objects.create(title=movie_title, duration=120)
        MovieTheater.objects.create(movie=movie, theater=self.theater)
        dataset = Dataset(headers=["movie", "theater", "id"])
        dataset.append([movie_title, "Cinemaxx", second_theater.pk])

        result = MovieTheaterResource().import_data(
            dataset,
            raise_errors=True,
        )

        self.assertEqual(second_theater.pk, 3)
        self.assertEqual(result.totals["new"], 1)
        self.assertEqual(
            set(movie.theaters.values_list("pk", flat=True)),
            {self.theater.pk, second_theater.pk},
        )
        self.assertFalse(duplicate_movie.theaters.exists())

    def test_import_skips_ambiguous_theaters_and_unknown_movies(self):
        Theater.objects.create(name="Cinemaxx", city="Berlin")
        Theater.objects.create(name="Cinemaxx", city="Hamburg")
        movie = Movie.objects.create(title="Known Film", duration=120)
        dataset = Dataset(headers=["movie", "theater"])
        dataset.append([movie.title, "Cinemaxx"])
        dataset.append(["Unknown Film", self.theater.name])

        result = MovieTheaterResource().import_data(
            dataset,
            raise_errors=True,
        )

        self.assertEqual(result.totals["skip"], 2)
        self.assertEqual(result.totals["error"], 0)
        self.assertEqual(MovieTheater.objects.count(), 0)


class MovieResourceTests(TestCase):
    def test_import_accepts_poster_and_trailer_urls_over_200_characters(self):
        poster_url = "https://example.com/" + "poster/" * 35 + "image.jpg"
        trailer_url = "https://example.com/" + "trailer/" * 30 + "video"
        dataset = Dataset(
            headers=["title", "duration", "poster_url", "trailer_url"]
        )
        dataset.append(
            ["Movie with long URLs", 120, poster_url, trailer_url]
        )

        result = MovieResource().import_data(dataset, raise_errors=True)

        self.assertEqual(result.totals["new"], 1)
        movie = Movie.objects.get(title="Movie with long URLs")
        self.assertEqual(movie.poster_url, poster_url)
        self.assertEqual(movie.trailer_url, trailer_url)

    def test_import_accepts_tbc_age_group_and_long_synopsis(self):
        synopsis = "Movie synopsis " * 100
        dataset = Dataset(
            headers=["title", "duration", "synopsis", "age_group"]
        )
        dataset.append(
            ["Movie with pending rating", 120, synopsis, "TBC"]
        )

        result = MovieResource().import_data(dataset, raise_errors=True)

        self.assertEqual(result.totals["new"], 1)
        movie = Movie.objects.get(title="Movie with pending rating")
        self.assertEqual(movie.age_group, "TBC")
        self.assertEqual(movie.synopsis, synopsis)

    def test_import_skips_existing_titles_and_imports_new_movies(self):
        existing_movie = Movie.objects.create(
            title="Existing Film",
            duration=120,
            synopsis="Original synopsis",
        )
        dataset = Dataset(headers=["title", "duration", "synopsis"])
        dataset.append(["Existing Film", 150, "Updated synopsis"])
        dataset.append(["New Film", 110, "New synopsis"])

        result = MovieResource().import_data(dataset, raise_errors=True)

        existing_movie.refresh_from_db()
        self.assertEqual(result.totals["new"], 1)
        self.assertEqual(result.totals["skip"], 1)
        self.assertEqual(Movie.objects.count(), 2)
        self.assertEqual(existing_movie.duration, 120)
        self.assertEqual(existing_movie.synopsis, "Original synopsis")

    def test_import_skips_existing_slugs_and_rows_missing_required_values(self):
        Movie.objects.create(
            title="Existing Film",
            slug="existing-film",
            duration=120,
        )
        dataset = Dataset(headers=["title", "slug", "duration", "synopsis"])
        dataset.append(["Another Film", "existing-film", 120, "Synopsis"])
        dataset.append(["Incomplete Film", "", None, None])

        result = MovieResource().import_data(dataset, raise_errors=True)

        self.assertEqual(result.totals["skip"], 2)
        self.assertEqual(result.totals["error"], 0)
        self.assertEqual(Movie.objects.count(), 1)


class ShowtimeResourceTests(TestCase):
    def test_import_accepts_zero_price(self):
        theater = Theater.objects.create(name="Cinema", city="Munich")
        Screen.objects.create(theater=theater, name="Screen 1")
        movie = Movie.objects.create(title="Film", duration=120)
        dataset = Dataset(headers=[
            "movie", "booking_link", "theater", "date", "start_time",
            "screen", "original_version", "price",
        ])
        dataset.append([
            movie.title, "https://example.com/tickets", theater.name,
            "2026-12-10", "18:00:00", "Screen 1", "False", "0",
        ])

        result = ShowtimeResource().import_data(dataset, raise_errors=True)

        self.assertEqual(result.totals["new"], 1)
        self.assertEqual(Showtime.objects.get().price, 0)

    def test_import_resolves_ambiguous_theater_from_movie_theater_link(self):
        for index in range(25):
            Theater.objects.create(
                name="Cinemaxx",
                city=f"Other city {index}",
            )
        theater = Theater.objects.create(name="Cinemaxx", city="München")
        screen = Screen.objects.create(theater=theater, name="Kino 07")
        Screen.objects.create(
            theater=Theater.objects.get(city="Other city 0"),
            name="Kino 07",
        )
        movie = Movie.objects.create(
            title="Zum Knallerpreis: Der perfekte Urlaub",
            duration=135,
        )
        MovieTheater.objects.create(movie=movie, theater=theater)
        dataset = Dataset(
            headers=[
                "movie",
                "booking_link",
                "theater",
                "date",
                "start_time",
                "end_time",
                "screen",
                "original_version",
                "formats",
                "price",
                "language",
                "wheelchair_accessible",
            ]
        )
        dataset.append(
            [
                movie.title,
                "https://example.com/tickets",
                "Cinemaxx",
                "2026-12-07",
                "14:30:00",
                "17:00:00",
                "Kino 07",
                "False",
                "2D",
                "5.00",
                "Deutsch",
                "True",
            ]
        )

        result = ShowtimeResource().import_data(dataset, raise_errors=True)

        self.assertEqual(result.totals["new"], 1)
        showtime = Showtime.objects.get()
        self.assertEqual(showtime.movie, movie)
        self.assertEqual(showtime.theater, theater)
        self.assertEqual(showtime.screen, screen)

    def test_import_matches_screen_by_theater_and_normalizes_numeric_padding(self):
        theaters = [
            Theater.objects.create(name="Mathäser", city="Munich"),
            Theater.objects.create(name="Cinema Center", city="Berlin"),
        ]
        screens = [
            Screen.objects.create(theater=theater, name="Kino 08")
            for theater in theaters
        ]
        movies = [
            Movie.objects.create(title="Film One", duration=120),
            Movie.objects.create(title="Film Two", duration=120),
        ]
        dataset = Dataset(
            headers=[
                "id",
                "booking_link",
                "date",
                "start_time",
                "end_time",
                "original_version",
                "price",
                "language",
                "wheelchair_accessible",
                "movie",
                "theater",
                "screen",
                "formats",
            ]
        )
        dataset.append(
            [
                "1",
                "https://example.com/tickets/1",
                "2026-12-10",
                "18:00:00",
                "",
                "False",
                "12.00",
                "Deutsch",
                "False",
                movies[0].title,
                theaters[0].name,
                "Kino 8",
                "",
            ]
        )
        dataset.append(
            [
                "1",
                "https://example.com/tickets/2",
                "2026-12-11",
                "18:00:00",
                "",
                "False",
                "12.00",
                "Deutsch",
                "False",
                movies[1].title,
                theaters[0].name,
                "Kino 8",
                "",
            ]
        )
        dataset.append(
            [
                "1",
                "https://example.com/tickets/3",
                "2026-12-12",
                "18:00:00",
                "",
                "False",
                "12.00",
                "Deutsch",
                "False",
                movies[0].title,
                theaters[1].name,
                "Kino 8",
                "",
            ]
        )

        result = ShowtimeResource().import_data(dataset, raise_errors=True)

        self.assertEqual(result.totals["new"], 3)
        self.assertEqual(Showtime.objects.count(), 3)
        self.assertEqual(
            set(Showtime.objects.values_list("screen_id", flat=True)),
            {screen.pk for screen in screens},
        )


class MovieListViewTests(TestCase):
    def test_upcoming_filter_requires_a_future_show_in_the_requested_area(self):
        now = timezone.make_aware(datetime(2026, 12, 20, 15, 0))
        munich = Theater.objects.create(name="Munich cinema", city="München")
        berlin = Theater.objects.create(name="Berlin cinema", city="Berlin")
        nearby = Theater.objects.create(name="Nearby cinema", city="Germering")
        screens = {
            theater.pk: Screen.objects.create(theater=theater, name="Screen 1")
            for theater in (munich, berlin, nearby)
        }

        def add_show(movie, theater, show_date, start_time):
            Showtime.objects.create(
                movie=movie,
                theater=theater,
                screen=screens[theater.pk],
                booking_link="https://example.com/tickets",
                date=show_date,
                start_time=start_time,
                original_version=False,
                price="12.00",
            )

        expired = Movie.objects.create(title="Expired", duration=120)
        MovieTheater.objects.create(movie=expired, theater=munich)
        add_show(expired, munich, now.date() - timedelta(days=1), time(20))
        add_show(expired, munich, now.date(), time(14, 59))
        add_show(expired, berlin, now.date() + timedelta(days=1), time(20))
        no_screenings = Movie.objects.create(title="No screenings", duration=120)
        MovieTheater.objects.create(movie=no_screenings, theater=munich)
        current = Movie.objects.create(title="Current", duration=120, age_group="0")
        add_show(current, munich, now.date(), time(15))
        add_show(current, munich, now.date(), time(16))
        future = Movie.objects.create(title="Future", duration=120)
        add_show(future, nearby, now.date() + timedelta(days=1), time(10))

        with patch("django.utils.timezone.now", return_value=now):
            response = self.client.get(
                "/api/movies", {"city": "München", "upcoming": "1"}
            )
            all_cities = self.client.get("/api/movies", {"upcoming": "1"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["title"] for item in response.json()], ["Current", "Future"]
        )
        self.assertEqual(response.json()[0]["age_group"], "0")
        self.assertEqual(
            [item["title"] for item in all_cities.json()],
            ["Current", "Expired", "Future"],
        )

    def test_munich_area_includes_nearby_cinema_movies(self):
        movie = Movie.objects.create(title="Nearby film", duration=120)
        theater = Theater.objects.create(name="Cineplex", city="Germering")
        screen = Screen.objects.create(theater=theater, name="Screen 1")
        Showtime.objects.create(
            movie=movie,
            theater=theater,
            screen=screen,
            booking_link="https://example.com/tickets",
            date=timezone.localdate(),
            start_time=time(20, 0),
            original_version=False,
            price="12.00",
        )

        response = self.client.get("/api/movies", {"city": "München"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual([item["title"] for item in response.json()], [movie.title])

    def test_includes_movies_with_showtimes_in_city_without_movie_theater_link(self):
        theater = Theater.objects.create(name="Mathäser", city="München")
        screen = Screen.objects.create(theater=theater, name="Kino 08")
        movie = Movie.objects.create(
            title="Film with showtime",
            duration=120,
            age_group="0",
        )
        Showtime.objects.create(
            movie=movie,
            booking_link="https://example.com/tickets",
            theater=theater,
            date=date(2026, 12, 7),
            start_time=time(20, 0),
            screen=screen,
            original_version=False,
            price="12.00",
        )

        request = RequestFactory().get("/api/movies", {"city": "München"})
        response = movie_list(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [item["title"] for item in json.loads(response.content)],
            [movie.title],
        )
        self.assertEqual(json.loads(response.content)[0]["age_group"], "0")


class MovieDetailViewTests(TestCase):
    def test_munich_area_includes_nearby_cinemas_but_not_other_cities(self):
        movie = Movie.objects.create(title="Regional film", duration=120)
        for name, city in [
            ("Mathäser", "München"),
            ("Cineplex", "Germering"),
            ("Cineplex", "Neufahrn"),
            ("Other cinema", "Berlin"),
        ]:
            theater = Theater.objects.create(name=name, city=city)
            screen = Screen.objects.create(theater=theater, name="Screen 1")
            Showtime.objects.create(
                movie=movie,
                theater=theater,
                screen=screen,
                booking_link="https://example.com/tickets",
                date=timezone.localdate(),
                start_time=time(20, 0),
                original_version=False,
                price="12.00",
            )

        for city in ["München", "Munich", "Muenchen"]:
            with self.subTest(city=city):
                response = self.client.get(
                    f"/api/movies/{movie.slug}", {"city": city}
                )
                self.assertEqual(response.status_code, 200)
                theaters = response.json()["showtimes_by_date"][0]["theaters"]
                self.assertEqual(
                    set(theaters),
                    {"Mathäser (München)", "Cineplex (Germering)", "Cineplex (Neufahrn)"},
                )

    def test_returns_zero_and_available_prices(self):
        theater = Theater.objects.create(name="Cinema", city="Munich")
        screen = Screen.objects.create(theater=theater, name="Screen 1")
        movie = Movie.objects.create(title="Film", duration=120)
        for hour, price in [(18, "0"), (20, "12.00")]:
            Showtime.objects.create(
                movie=movie,
                booking_link="https://example.com/tickets",
                theater=theater,
                date=timezone.localdate(),
                start_time=time(hour, 0),
                screen=screen,
                original_version=False,
                price=price,
            )

        response = self.client.get(f"/api/movies/{movie.slug}")

        self.assertEqual(response.status_code, 200)
        shows = json.loads(response.content)["showtimes_by_date"][0]["theaters"]["Cinema (Munich)"]
        self.assertEqual([show["price"] for show in shows], [0, 12])

    def test_route_accepts_unicode_movie_slugs(self):
        movie = Movie.objects.create(
            title="2 Aile Arasinda (türk.)",
            slug="2-aile-arasinda-türk",
            duration=120,
            age_group="TBC",
        )

        response = self.client.get(
            f"/api/movies/{movie.slug}",
            {"city": "München"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(json.loads(response.content)["age_group"], "TBC")

    def test_includes_all_today_and_future_showtimes_around_release_date(self):
        today = timezone.localdate()
        theater = Theater.objects.create(name="Mathäser", city="München")
        screen = Screen.objects.create(theater=theater, name="Kino 08")
        movie = Movie.objects.create(
            title="Film with extended schedule",
            duration=120,
            release_date=today + timedelta(days=12),
        )
        show_dates = [
            today,
            today + timedelta(days=10),
            today + timedelta(days=14),
        ]
        for show_date in show_dates:
            Showtime.objects.create(
                movie=movie,
                booking_link="https://example.com/tickets",
                theater=theater,
                date=show_date,
                start_time=time(21, 45) if show_date == today else time(20, 0),
                screen=screen,
                original_version=False,
                price="12.00",
            )

        request = RequestFactory().get(
            f"/api/movies/{movie.slug}",
            {"city": "München"},
        )
        late_today = timezone.make_aware(datetime.combine(today, time(23, 59)))
        with patch("cinemas.views.timezone.now", return_value=late_today):
            response = movie_detail(request, movie.slug)
        data = json.loads(response.content)

        self.assertEqual(
            [showtime["date"] for showtime in data["showtimes_by_date"]],
            [show_date.isoformat() for show_date in show_dates],
        )
