from django.shortcuts import render
from django.http import JsonResponse
from django.db import connection, reset_queries
from django.conf import settings
from movies.models import Movie, Rating, Tag, Genre
import time

def lab1_n_plus_one_problem(request):
    reset_queries()
    start_time = time.time()
    
    movies = Movie.objects.all()[:50]
    
    results = []
    for movie in movies:
        movie_data = {
            'title': movie.title,
            'year': movie.release_year,
            'ratings_count': movie.ratings.count(),
            'tags_count': movie.tags.count(),
            'genres': [g.name for g in movie.genres.all()],
        }
        results.append(movie_data)
    
    execution_time = time.time() - start_time
    query_count = len(connection.queries)
    
    return JsonResponse({
        'method': 'N+1 Problem (Bad)',
        'movies_processed': len(results),
        'query_count': query_count,
        'execution_time': f'{execution_time:.4f}s',
        'sample_data': results[:5],
    })


def lab1_select_related(request):
    reset_queries()
    start_time = time.time()
    
    ratings = Rating.objects.select_related('movie', 'user').all()[:100]
    
    results = []
    for rating in ratings:
        results.append({
            'movie_title': rating.movie.title,
            'user_id': rating.user.user_id_original,
            'rating': rating.rating,
            'timestamp': rating.timestamp,
        })
    
    execution_time = time.time() - start_time
    query_count = len(connection.queries)
    
    return JsonResponse({
        'method': 'select_related (Optimized)',
        'ratings_processed': len(results),
        'query_count': query_count,
        'execution_time': f'{execution_time:.4f}s',
        'sample_data': results[:5],
    })


def lab1_prefetch_related(request):
    reset_queries()
    start_time = time.time()
    
    movies = Movie.objects.prefetch_related('genres', 'ratings', 'tags').all()[:50]
    
    results = []
    for movie in movies:
        movie_data = {
            'title': movie.title,
            'year': movie.release_year,
            'genres': [g.name for g in movie.genres.all()],
            'ratings_count': len(movie.ratings.all()),
            'tags_count': len(movie.tags.all()),
        }
        results.append(movie_data)
    
    execution_time = time.time() - start_time
    query_count = len(connection.queries)
    
    return JsonResponse({
        'method': 'prefetch_related (Optimized)',
        'movies_processed': len(results),
        'query_count': query_count,
        'execution_time': f'{execution_time:.4f}s',
        'sample_data': results[:5],
    })


def lab1_comparison(request):
    methods = []
    
    reset_queries()
    start = time.time()
    bad_movies = Movie.objects.all()[:30]
    bad_results = []
    for m in bad_movies:
        bad_results.append({
            'title': m.title,
            'genres': [g.name for g in m.genres.all()],
            'ratings': m.ratings.count()
        })
    methods.append({
        'method': 'Without Optimization',
        'queries': len(connection.queries),
        'time': f'{time.time() - start:.4f}s'
    })
    
    reset_queries()
    start = time.time()
    good_movies = Movie.objects.prefetch_related('genres', 'ratings').all()[:30]
    good_results = []
    for m in good_movies:
        good_results.append({
            'title': m.title,
            'genres': [g.name for g in m.genres.all()],
            'ratings': len(m.ratings.all())
        })
    methods.append({
        'method': 'With prefetch_related',
        'queries': len(connection.queries),
        'time': f'{time.time() - start:.4f}s'
    })
    
    return JsonResponse({
        'comparison': methods,
        'improvement': f'{methods[0]["queries"] - methods[1]["queries"]} fewer queries'
    })