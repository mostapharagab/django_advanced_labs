from django.contrib import admin
from movies.models import Movie, Genre, UserProfile, Rating, Tag

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ['movie_id', 'title', 'release_year', 'created_at']
    list_filter = ['release_year', 'created_at']
    search_fields = ['title', 'movie_id']
    filter_horizontal = ['genres']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 50

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']
    search_fields = ['name']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user_id_original', 'user', 'created_at']
    search_fields = ['user_id_original', 'user__username']
    readonly_fields = ['created_at']

@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'movie', 'rating', 'timestamp']
    list_filter = ['rating', 'created_at']
    search_fields = ['movie__title', 'user__user_id_original']
    readonly_fields = ['created_at']
    list_per_page = 100

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'movie', 'tag', 'timestamp']
    list_filter = ['created_at']
    search_fields = ['tag', 'movie__title']
    readonly_fields = ['created_at']
    list_per_page = 100