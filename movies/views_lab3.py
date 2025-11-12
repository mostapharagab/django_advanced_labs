from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Count, Avg, Prefetch
from django.db import connection, reset_queries
from movies.models import Movie, Rating, Tag
import cProfile
import pstats
import io
import time

def lab3_heavy_view_unoptimized(request):
    reset_queries()
    start_time = time.time()
    
    movies = Movie.objects.all()[:100]
    results = []
    
    for movie in movies:
        genres = [g.name for g in movie.genres.all()]
        
        ratings = movie.ratings.all()
        avg_rating = sum(r.rating for r in ratings) / len(ratings) if ratings else 0
        
        tags = movie.tags.all()
        tag_list = [t.tag for t in tags]
        
        results.append({
            'title': movie.title,
            'year': movie.release_year,
            'genres': genres,
            'avg_rating': round(avg_rating, 2),
            'ratings_count': len(ratings),
            'tags': tag_list[:5]
        })
    
    execution_time = time.time() - start_time
    query_count = len(connection.queries)
    
    return JsonResponse({
        'status': 'UNOPTIMIZED - N+1 Problem',
        'movies_processed': len(results),
        'total_queries': query_count,
        'execution_time': f'{execution_time:.4f}s',
        'sample_data': results[:3],
        'queries_per_movie': f'{query_count / len(results):.1f}',
        'note': 'Check Django Debug Toolbar and Silk for detailed analysis'
    })


def lab3_heavy_view_optimized(request):
    reset_queries()
    start_time = time.time()
    
    movies = Movie.objects.prefetch_related(
        'genres',
        Prefetch('ratings', queryset=Rating.objects.only('rating')),
        Prefetch('tags', queryset=Tag.objects.only('tag'))
    ).annotate(
        avg_rating=Avg('ratings__rating'),
        ratings_count=Count('ratings')
    )[:100]
    
    results = []
    for movie in movies:
        results.append({
            'title': movie.title,
            'year': movie.release_year,
            'genres': [g.name for g in movie.genres.all()],
            'avg_rating': round(movie.avg_rating or 0, 2),
            'ratings_count': movie.ratings_count,
            'tags': [t.tag for t in list(movie.tags.all())[:5]]
        })
    
    execution_time = time.time() - start_time
    query_count = len(connection.queries)
    
    return JsonResponse({
        'status': 'OPTIMIZED - prefetch_related + annotate',
        'movies_processed': len(results),
        'total_queries': query_count,
        'execution_time': f'{execution_time:.4f}s',
        'sample_data': results[:3],
        'note': 'Compare with unoptimized version in Debug Toolbar/Silk'
    })


def lab3_cprofile_test(request):
    profiler = cProfile.Profile()
    profiler.enable()
    
    movies = Movie.objects.prefetch_related('genres', 'ratings').all()[:50]
    results = []
    
    for movie in movies:
        genres = [g.name for g in movie.genres.all()]
        ratings = list(movie.ratings.all()[:10])
        
        results.append({
            'title': movie.title,
            'genres': genres,
            'ratings_count': len(ratings)
        })
    
    profiler.disable()
    
    s = io.StringIO()
    ps = pstats.Stats(profiler, stream=s).sort_stats('cumulative')
    ps.print_stats(20)
    
    profile_output = s.getvalue()
    
    lines = profile_output.split('\n')
    profile_summary = '\n'.join(lines[:25])
    
    return JsonResponse({
        'movies_processed': len(results),
        'profiling_tool': 'cProfile',
        'top_functions': profile_summary,
        'note': 'Shows function call times and counts',
        'sample_data': results[:3]
    })


def lab3_analysis_dashboard(request):
    return render(request, 'movies/lab3_dashboard.html', {
        'endpoints': [
            {
                'name': 'Unoptimized Heavy View',
                'url': '/movies/lab3/heavy-unoptimized/',
                'description': 'N+1 problem demonstration'
            },
            {
                'name': 'Optimized Heavy View',
                'url': '/movies/lab3/heavy-optimized/',
                'description': 'Optimized with prefetch_related'
            },
            {
                'name': 'cProfile Test',
                'url': '/movies/lab3/cprofile/',
                'description': 'Python profiling analysis'
            },
            {
                'name': 'Debug Toolbar',
                'url': '/__debug__/',
                'description': 'Django Debug Toolbar panel'
            },
            {
                'name': 'Silk Profiling',
                'url': '/silk/',
                'description': 'Request profiling and analysis'
            }
        ]
    })


def lab3_bottleneck_detection(request):
    reset_queries()
    start = time.time()
    
    bottleneck_query = Movie.objects.all()
    for movie in bottleneck_query[:50]:
        _ = movie.ratings.count()
        _ = movie.tags.count()
        _ = list(movie.genres.all())
    
    slow_time = time.time() - start
    slow_queries = len(connection.queries)
    
    reset_queries()
    start = time.time()
    
    optimized = Movie.objects.prefetch_related(
        'genres', 'ratings', 'tags'
    ).annotate(
        ratings_count=Count('ratings'),
        tags_count=Count('tags', distinct=True)
    )[:50]
    
    for movie in optimized:
        _ = movie.ratings_count
        _ = movie.tags_count
        _ = list(movie.genres.all())
    
    fast_time = time.time() - start
    fast_queries = len(connection.queries)
    
    return JsonResponse({
        'bottleneck_detected': {
            'issue': 'Multiple count() and all() calls per movie',
            'queries': slow_queries,
            'time': f'{slow_time:.4f}s'
        },
        'optimization_applied': {
            'solution': 'prefetch_related + annotate with Count',
            'queries': fast_queries,
            'time': f'{fast_time:.4f}s'
        },
        'improvement': {
            'queries_reduced': f'{slow_queries - fast_queries} queries saved',
            'speedup': f'{slow_time / fast_time:.2f}x faster',
            'query_reduction_percent': f'{((slow_queries - fast_queries) / slow_queries * 100):.1f}%'
        }
    })