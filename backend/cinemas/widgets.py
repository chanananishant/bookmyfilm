import re

from import_export.widgets import ForeignKeyWidget, ManyToManyWidget
from .models import Movie, MovieTheater, Screen, Theater
        
class TheaterForeignKeyWidget(ForeignKeyWidget):
    def __init__(self):
        super().__init__(Theater, "name")

    def render(self, value, obj=None, **kwargs):
        if not value:
            return ""

        return f"{value.name} ({value.city})"

    def clean(self, value, row=None, **kwargs):
        if value is None or value == "":
            return None

        value = str(value).strip()

        if value.endswith(")") and "(" in value:
            name, city = value.rsplit("(", 1)

            name = name.strip()
            city = city.replace(")", "").strip()

            theater, _ = Theater.objects.get_or_create(
                name=name,
                city=city
            )

            return theater

        try:
            return Theater.objects.get(name=value)
        except Theater.DoesNotExist:
            if value.isdecimal():
                return Theater.objects.get(pk=int(value))
            raise

class TheaterManyToManyWidget(ManyToManyWidget):

    def __init__(self):
        super().__init__(Theater, separator=",")

    def render(self, value, obj=None, **kwargs):
        try:
            print("RENDER VALUE:", value, type(value))

            if value is None:
                return ""

            return ", ".join(str(theater) for theater in value.all())
        except AttributeError:
            return ""

    def clean(self, value, row=None, **kwargs):
        if not value:
            return []

        theaters = []

        for item in value.split(","):
            item = item.strip()

            name, city = item.rsplit("(", 1)

            theaters.append(
                Theater.objects.get(
                    name=name.strip(),
                    city=city[:-1].strip()
                )
            )

        return theaters


class MovieForeignKeyWidget(ForeignKeyWidget):
    def __init__(self):
        super().__init__(Movie, "title")

    def render(self, value, obj=None, **kwargs):
        return value.title if value else ""

    def clean(self, value, row=None, **kwargs):
        if not value:
            return None

        return Movie.objects.get(title=value)


class MovieTheaterMovieWidget(ForeignKeyWidget):
    def __init__(self):
        super().__init__(Movie, "title")

    def clean(self, value, row=None, **kwargs):
        if value is None or not str(value).strip():
            return None

        matches = Movie.objects.filter(title=str(value).strip()).order_by("pk")
        movie_with_theaters = (
            matches.filter(theaters__isnull=False).distinct().first()
        )
        return movie_with_theaters or matches.first()


class MovieTheaterTheaterWidget(ForeignKeyWidget):
    def __init__(self):
        super().__init__(Theater, "name")

    def clean(self, value, row=None, **kwargs):
        if value is None or not str(value).strip():
            return None

        value = str(value).strip()

        if value.endswith(")") and "(" in value:
            name, city = value.rsplit("(", 1)
            matches = list(
                Theater.objects.filter(
                    name=name.strip(),
                    city=city[:-1].strip(),
                )[:2]
            )
            return matches[0] if len(matches) == 1 else None

        theater_id = row.get("id") if row else None
        if theater_id is not None and str(theater_id).isdecimal():
            theater = Theater.objects.filter(pk=int(theater_id)).first()
            if theater is not None:
                return (
                    theater
                    if theater.name.casefold() == value.casefold()
                    else None
                )

        matches = list(Theater.objects.filter(name=value)[:2])
        if len(matches) == 1:
            return matches[0]
        if matches:
            return None

        if value.isdecimal():
            return Theater.objects.filter(pk=int(value)).first()

        return None


class ShowtimeTheaterForeignKeyWidget(TheaterForeignKeyWidget):
    def clean(self, value, row=None, **kwargs):
        if value is None or not str(value).strip():
            return None

        value = str(value).strip()

        if value.endswith(")") and "(" in value:
            name, city = value.rsplit("(", 1)
            matches = list(
                Theater.objects.filter(
                    name=name.strip(),
                    city=city[:-1].strip(),
                )[:2]
            )
            return matches[0] if len(matches) == 1 else None

        theater_id = row.get("theater_id") if row else None
        if theater_id is not None and str(theater_id).isdecimal():
            theater = Theater.objects.filter(pk=int(theater_id)).first()
            if theater is not None:
                return (
                    theater
                    if theater.name.casefold() == value.casefold()
                    else None
                )

        matches = Theater.objects.filter(name=value)
        match_count = matches.count()
        if match_count == 1:
            return matches.first()
        if not match_count:
            if value.isdecimal():
                return Theater.objects.filter(pk=int(value)).first()
            return None

        movie_title = row.get("movie") if row else None
        if not movie_title:
            return None

        theater_ids = list(
            MovieTheater.objects.filter(
                movie__title=str(movie_title).strip(),
                theater__in=matches,
            )
            .values_list("theater_id", flat=True)
            .distinct()[:2]
        )
        if len(theater_ids) == 1:
            return Theater.objects.get(pk=theater_ids[0])

        return None


class ScreenForeignKeyWidget(ForeignKeyWidget):
    def __init__(self):
        super().__init__(Screen, "name")

    def clean(self, value, row=None, **kwargs):
        if value is None or value == "":
            return None

        theater_value = row.get("theater") if row else None
        if not theater_value:
            return super().clean(value, row=row, **kwargs)

        theater = ShowtimeTheaterForeignKeyWidget().clean(
            theater_value,
            row=row,
        )
        if theater is None:
            return None

        screen_name = str(value).strip()
        try:
            return Screen.objects.get(name=screen_name, theater=theater)
        except Screen.DoesNotExist:
            normalized_name = self._normalize_name(screen_name)
            matches = [
                screen
                for screen in Screen.objects.filter(theater=theater)
                if self._normalize_name(screen.name) == normalized_name
            ]
            if len(matches) == 1:
                return matches[0]
            if len(matches) > 1:
                raise Screen.MultipleObjectsReturned(
                    f"Multiple screens in {theater} match {screen_name!r}."
                )
            raise

    @staticmethod
    def _normalize_name(name):
        return re.sub(r"\b0+(\d+)\b", r"\1", name).casefold()