from django.db import models
from django.contrib.auth.models import User

class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True, db_index=True)
    
    class Meta:
        db_table = 'genres'
        indexes = [
            models.Index(fields=['name'], name='genre_name_idx'),
        ]
    
    def __str__(self):
        return self.name


class Movie(models.Model):
    movie_id = models.IntegerField(unique=True, db_index=True)
    title = models.CharField(max_length=500)
    release_year = models.IntegerField(null=True, blank=True)
    genres = models.ManyToManyField(Genre, related_name='movies')
    imdb_id = models.CharField(max_length=20, null=True, blank=True)
    tmdb_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'movies'
        indexes = [
            models.Index(fields=['movie_id'], name='movie_id_idx'),
            models.Index(fields=['title'], name='movie_title_idx'),
            models.Index(fields=['release_year'], name='movie_year_idx'),
            models.Index(fields=['-created_at'], name='movie_created_idx'),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} ({self.release_year})"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    user_id_original = models.IntegerField(unique=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'user_profiles'
        indexes = [
            models.Index(fields=['user_id_original'], name='user_orig_id_idx'),
        ]
    
    def __str__(self):
        return f"User {self.user_id_original}"


class Rating(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='ratings')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='ratings')
    rating = models.FloatField()
    timestamp = models.BigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'ratings'
        unique_together = [['user', 'movie']]
        indexes = [
            models.Index(fields=['rating'], name='rating_value_idx'),
            models.Index(fields=['timestamp'], name='rating_time_idx'),
            models.Index(fields=['movie', 'rating'], name='movie_rating_idx'),
        ]
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user} rated {self.movie}: {self.rating}"


class Tag(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='tags')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='tags')
    tag = models.CharField(max_length=200, db_index=True)
    timestamp = models.BigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tags'
        indexes = [
            models.Index(fields=['tag'], name='tag_value_idx'),
            models.Index(fields=['timestamp'], name='tag_time_idx'),
        ]
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user} tagged {self.movie}: {self.tag}"