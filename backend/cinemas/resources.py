# cinemas/resources.py

from import_export import resources, fields
from import_export.widgets import ForeignKeyWidget, ManyToManyWidget
from django.utils.text import slugify

from .widgets import (
    TheaterForeignKeyWidget,
    TheaterManyToManyWidget,
    MovieTheaterMovieWidget,
    MovieTheaterTheaterWidget,
    ScreenForeignKeyWidget,
    ShowtimeTheaterForeignKeyWidget,
)

from .models import (
    Movie,
    Person,
    Theater,
    Showtime,
    Screen,
    Format,
    MovieTheater
)

class TheaterResource(resources.ModelResource):
    display_name = fields.Field(column_name="display_name")

    class Meta:
        model = Theater
        fields = ("id", "name", "city", "display_name")

    def dehydrate_display_name(self, obj):
        return f"{obj.name} ({obj.city})"


class MovieResource(resources.ModelResource):
    class Meta:
        model = Movie

    def skip_row(self, instance, original, row, import_validation_errors=None):
        if import_validation_errors:
            return True

        if any(
            field.attname != "slug"
            and not field.null
            and getattr(instance, field.attname) is None
            for field in instance._meta.concrete_fields
            if not field.primary_key
        ):
            return True

        if not instance.title:
            return True

        slug = instance.slug or slugify(instance.title)
        if (
            Movie.objects.filter(title=instance.title).exists()
            or Movie.objects.filter(slug=slug).exists()
        ):
            return True

        return super().skip_row(
            instance,
            original,
            row,
            import_validation_errors=import_validation_errors,
        )


class MovieTheaterResource(resources.ModelResource):

    movie = fields.Field(
        column_name="movie",
        attribute="movie",
        widget=MovieTheaterMovieWidget()
    )

    theater = fields.Field(
        column_name="theater",
        attribute="theater",
        widget=MovieTheaterTheaterWidget()
    )

    class Meta:
        model = MovieTheater
        import_id_fields = ("movie", "theater")
        fields = (
            "movie",
            "theater",
        )
        export_order = (
            "movie",
            "theater",
        )

    def skip_row(self, instance, original, row, import_validation_errors=None):
        if instance.movie_id is None or instance.theater_id is None:
            return True

        return super().skip_row(
            instance,
            original,
            row,
            import_validation_errors=import_validation_errors,
        )


class ScreenResource(resources.ModelResource):
    theater = fields.Field(
        column_name='theater',
        attribute='theater',
        widget=TheaterForeignKeyWidget()
    )

    class Meta:
        model = Screen
        fields = ("id", "name", "theater")


class ShowtimeResource(resources.ModelResource):
    movie = fields.Field(
        column_name='movie',
        attribute='movie',
        widget=ForeignKeyWidget(Movie, 'title')
    )

    theater = fields.Field(
        column_name='theater',
        attribute='theater',
        widget=ShowtimeTheaterForeignKeyWidget()
    )

    screen = fields.Field(
        column_name='screen',
        attribute='screen',
        widget=ScreenForeignKeyWidget()
    )

    formats = fields.Field(
        column_name='formats',
        attribute='formats',
        widget=ManyToManyWidget(Format, field='name')
    )

    class Meta:
        model = Showtime
        import_id_fields = ("movie", "theater", "screen", "date", "start_time")
        exclude = ("id",)