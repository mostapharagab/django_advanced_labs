from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Q, F, Count, Avg
from django.db import connection, reset_queries
from movies.models import Movie, Rating, Genre
import time

def lab2_dynamic_filter_q(request):
    reset_queries()
    
    search_term = request.GET.get('search', 'love')
    min_year = int(request.GET.get('min_year', 2000))
    max_year = int(request.GET.get('max_year', 2020))
    genre_name = request.GET.get('genre', 'Drama')
    
    query = Q()
    
    if search_term:
        query &= (Q(title__icontains=search_term) | Q(tags__tag__icontains=search_term))
    
    if min_year and max_year:
        query &= Q(release_year__gte=min_year) & Q(release_year__lte=max_year)
    
    if genre_name:
        query &= Q(genres__name__iexact=genre_name)
    
    movies = Movie.objects.filter(query).distinct()[:20]
    
    results = [{
        'title': m.title,
        'year': m.release_year,
        'movie_id': m.movie_id
    } for m in movies]
    
    return JsonResponse({
        'filters_applied': {
            'search': search_term,
            'year_range': f'{min_year}-{max_year}',
            'genre': genre_name
        },
        'results_count': len(results),
        'query_count': len(connection.queries),
        'results': results
    })


def lab2_update_with_f(request):
    reset_queries()
    start_time = time.time()
    
    updated = Rating.objects.filter(rating__lt=3.0).update(
        rating=F('rating') + 0.5
    )
    
    execution_time = time.time() - start_time
    
    sample_ratings = Rating.objects.filter(rating__gte=3.0, rating__lte=3.5)[:10].values(
        'movie__title', 'rating', 'user__user_id_original'
    )
    
    return JsonResponse({
        'operation': 'Update ratings < 3.0 using F()',
        'rows_updated': updated,
        'execution_time': f'{execution_time:.4f}s',
        'query_count': len(connection.queries),
        'sample_updated': list(sample_ratings)
    })


def lab2_only_defer(request):
    reset_queries()
    
    movies_only = Movie.objects.only('title', 'release_year')[:20]
    only_results = [{'title': m.title, 'year': m.release_year} for m in movies_only]
    only_queries = len(connection.queries)
    
    reset_queries()
    
    movies_defer = Movie.objects.defer('created_at', 'updated_at', 'imdb_id', 'tmdb_id')[:20]
    defer_results = [{'title': m.title, 'year': m.release_year} for m in movies_defer]
    defer_queries = len(connection.queries)
    
    return JsonResponse({
        'only_method': {
            'description': 'Load only title and year',
            'queries': only_queries,
            'sample': only_results[:5]
        },
        'defer_method': {
            'description': 'Defer timestamps and ids',
            'queries': defer_queries,
            'sample': defer_results[:5]
        }
    })


def lab2_values_dict(request):
    reset_queries()
    
    movies_dict = Movie.objects.values('movie_id', 'title', 'release_year')[:20]
    
    results = list(movies_dict)
    
    return JsonResponse({
        'method': 'values() - Returns dict',
        'query_count': len(connection.queries),
        'results_count': len(results),
        'data_type': str(type(results[0])),
        'sample': results[:5]
    })


def lab2_values_list_tuple(request):
    reset_queries()
    
    movies_tuple = Movie.objects.values_list('movie_id', 'title', 'release_year')[:20]
    movies_flat = Movie.objects.values_list('title', flat=True)[:20]
    
    return JsonResponse({
        'values_list_method': {
            'description': 'Returns tuples',
            'query_count': len(connection.queries),
            'data_type': 'tuple',
            'sample': [list(t) for t in list(movies_tuple)[:5]]
        },
        'values_list_flat': {
            'description': 'Returns flat list',
            'sample': list(movies_flat)[:10]
        }
    })


def lab2_index_performance(request):
    n = int(request.GET.get('n', 100))
    
    reset_queries()
    start = time.time()
    indexed = list(Movie.objects.filter(movie_id__lte=n).values('movie_id', 'title'))
    indexed_time = time.time() - start
    indexed_queries = len(connection.queries)
    
    reset_queries()
    start = time.time()
    non_indexed = list(Movie.objects.filter(title__icontains='the')[:n].values('title'))
    non_indexed_time = time.time() - start
    non_indexed_queries = len(connection.queries)
    
    return JsonResponse({
        'test_params': {'n_records': n},
        'indexed_field': {
            'field': 'movie_id (indexed)',
            'time': f'{indexed_time:.4f}s',
            'queries': indexed_queries,
            'sample_count': len(indexed)
        },
        'non_indexed_field': {
            'field': 'title contains (non-indexed search)',
            'time': f'{non_indexed_time:.4f}s',
            'queries': non_indexed_queries,
            'sample_count': len(non_indexed)
        },
        'performance_ratio': f'{non_indexed_time / indexed_time:.2f}x slower'
    })


def lab2_conn_max_age_test(request):
    from django.db import connections
    
    db_conn = connections['default']
    
    return JsonResponse({
        'current_conn_max_age': db_conn.settings_dict.get('CONN_MAX_AGE', 0),
        'description': 'Connection pooling duration in seconds',
        'recommendation': 'Set to 600 for production',
        'note': 'Change CONN_MAX_AGE in settings.DATABASES and restart server to test'
    })