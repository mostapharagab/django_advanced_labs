from django.urls import path
from movies import views_lab1, views_lab2, views_lab3

app_name = 'movies'

urlpatterns = [
    path('lab1/n-plus-one/', views_lab1.lab1_n_plus_one_problem, name='lab1_n_plus_one'),
    path('lab1/select-related/', views_lab1.lab1_select_related, name='lab1_select_related'),
    path('lab1/prefetch-related/', views_lab1.lab1_prefetch_related, name='lab1_prefetch_related'),
    path('lab1/comparison/', views_lab1.lab1_comparison, name='lab1_comparison'),
    
    path('lab2/dynamic-filter/', views_lab2.lab2_dynamic_filter_q, name='lab2_dynamic_filter'),
    path('lab2/update-f/', views_lab2.lab2_update_with_f, name='lab2_update_f'),
    path('lab2/only-defer/', views_lab2.lab2_only_defer, name='lab2_only_defer'),
    path('lab2/values-dict/', views_lab2.lab2_values_dict, name='lab2_values_dict'),
    path('lab2/values-tuple/', views_lab2.lab2_values_list_tuple, name='lab2_values_tuple'),
    path('lab2/index-performance/', views_lab2.lab2_index_performance, name='lab2_index_performance'),
    path('lab2/conn-max-age/', views_lab2.lab2_conn_max_age_test, name='lab2_conn_max_age'),
    
    path('lab3/heavy-unoptimized/', views_lab3.lab3_heavy_view_unoptimized, name='lab3_heavy_unoptimized'),
    path('lab3/heavy-optimized/', views_lab3.lab3_heavy_view_optimized, name='lab3_heavy_optimized'),
    path('lab3/cprofile/', views_lab3.lab3_cprofile_test, name='lab3_cprofile'),
    path('lab3/dashboard/', views_lab3.lab3_analysis_dashboard, name='lab3_dashboard'),
    path('lab3/bottleneck/', views_lab3.lab3_bottleneck_detection, name='lab3_bottleneck'),
]