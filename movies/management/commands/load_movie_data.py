import csv
import re
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction
from movies.models import Movie, Genre, UserProfile, Rating, Tag

class Command(BaseCommand):
    help = 'Load MovieLens dataset into database'

    def add_arguments(self, parser):
        parser.add_argument('data_dir', type=str, help='Path to MovieLens data directory')

    def handle(self, *args, **options):
        data_dir = options['data_dir']
        
        self.stdout.write(self.style.SUCCESS('Starting data import...'))
        
        self.load_movies(f'{data_dir}/movies.csv')
        self.load_ratings(f'{data_dir}/ratings.csv')
        self.load_tags(f'{data_dir}/tags.csv')
        self.load_links(f'{data_dir}/links.csv')
        
        self.stdout.write(self.style.SUCCESS('Data import completed successfully!'))

    @transaction.atomic
    def load_movies(self, filepath):
        self.stdout.write('Loading movies...')
        
        genre_cache = {}
        movies_to_create = []
        movie_genre_relations = []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                movie_id = int(row['movieId'])
                title_full = row['title']
                
                year_match = re.search(r'\((\d{4})\)', title_full)
                release_year = int(year_match.group(1)) if year_match else None
                title = re.sub(r'\s*\(\d{4}\)\s*$', '', title_full).strip()
                
                movie = Movie(
                    movie_id=movie_id,
                    title=title,
                    release_year=release_year
                )
                movies_to_create.append(movie)
                
                genres = row['genres'].split('|')
                for genre_name in genres:
                    if genre_name and genre_name != '(no genres listed)':
                        if genre_name not in genre_cache:
                            genre, _ = Genre.objects.get_or_create(name=genre_name)
                            genre_cache[genre_name] = genre
                        movie_genre_relations.append((movie_id, genre_name))
        
        Movie.objects.bulk_create(movies_to_create, batch_size=1000)
        
        movie_lookup = {m.movie_id: m for m in Movie.objects.all()}
        through_model = Movie.genres.through
        relations = []
        
        for movie_id, genre_name in movie_genre_relations:
            if movie_id in movie_lookup and genre_name in genre_cache:
                relations.append(
                    through_model(
                        movie_id=movie_lookup[movie_id].id,
                        genre_id=genre_cache[genre_name].id
                    )
                )
        
        through_model.objects.bulk_create(relations, batch_size=1000)
        
        self.stdout.write(self.style.SUCCESS(f'Loaded {len(movies_to_create)} movies'))

    @transaction.atomic
    def load_ratings(self, filepath):
        self.stdout.write('Loading ratings...')
        
        user_cache = {}
        ratings_to_create = []
        movie_lookup = {m.movie_id: m for m in Movie.objects.all()}
        
        default_user, _ = User.objects.get_or_create(username='default_user')
        
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                user_id = int(row['userId'])
                movie_id = int(row['movieId'])
                
                if movie_id not in movie_lookup:
                    continue
                
                if user_id not in user_cache:
                    user, _ = User.objects.get_or_create(
                        username=f'user_{user_id}',
                        defaults={'email': f'user{user_id}@example.com'}
                    )
                    profile, _ = UserProfile.objects.get_or_create(
                        user_id_original=user_id,
                        defaults={'user': user}
                    )
                    user_cache[user_id] = profile
                
                rating = Rating(
                    user=user_cache[user_id],
                    movie=movie_lookup[movie_id],
                    rating=float(row['rating']),
                    timestamp=int(row['timestamp'])
                )
                ratings_to_create.append(rating)
                
                if len(ratings_to_create) >= 5000:
                    Rating.objects.bulk_create(ratings_to_create, ignore_conflicts=True)
                    ratings_to_create = []
        
        if ratings_to_create:
            Rating.objects.bulk_create(ratings_to_create, ignore_conflicts=True)
        
        self.stdout.write(self.style.SUCCESS(f'Loaded ratings'))

    @transaction.atomic
    def load_tags(self, filepath):
        self.stdout.write('Loading tags...')
        
        user_cache = {p.user_id_original: p for p in UserProfile.objects.all()}
        movie_lookup = {m.movie_id: m for m in Movie.objects.all()}
        tags_to_create = []
        
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                user_id = int(row['userId'])
                movie_id = int(row['movieId'])
                
                if user_id not in user_cache or movie_id not in movie_lookup:
                    continue
                
                tag = Tag(
                    user=user_cache[user_id],
                    movie=movie_lookup[movie_id],
                    tag=row['tag'],
                    timestamp=int(row['timestamp'])
                )
                tags_to_create.append(tag)
                
                if len(tags_to_create) >= 1000:
                    Tag.objects.bulk_create(tags_to_create)
                    tags_to_create = []
        
        if tags_to_create:
            Tag.objects.bulk_create(tags_to_create)
        
        self.stdout.write(self.style.SUCCESS(f'Loaded tags'))

    @transaction.atomic
    def load_links(self, filepath):
        self.stdout.write('Loading links...')
        
        movie_lookup = {m.movie_id: m for m in Movie.objects.all()}
        
        with open(filepath, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            movies_to_update = []
            
            for row in reader:
                movie_id = int(row['movieId'])
                if movie_id in movie_lookup:
                    movie = movie_lookup[movie_id]
                    movie.imdb_id = row['imdbId']
                    movie.tmdb_id = int(row['tmdbId']) if row['tmdbId'] else None
                    movies_to_update.append(movie)
                    
                    if len(movies_to_update) >= 1000:
                        Movie.objects.bulk_update(movies_to_update, ['imdb_id', 'tmdb_id'])
                        movies_to_update = []
            
            if movies_to_update:
                Movie.objects.bulk_update(movies_to_update, ['imdb_id', 'tmdb_id'])
        
        self.stdout.write(self.style.SUCCESS(f'Loaded links'))