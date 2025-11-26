from django.urls import path
from . import views
from .views import ScoreCreateView,StudentScoreListView,StudentScoreDetailView,TestTypeListView

app_name='scoreapp'

urlpatterns=[
    path('',views.IndexView.as_view(),
         name='index'),

    #年度でテストを探す
    path('search/',views.SearchView.as_view(),
         name='search_test'),
         
     
    path('test_type_list/<int:year>/<str:term>/', TestTypeListView.as_view(), name='test_type_list'),

    # 学期単位で学生一覧
    path('student_score/<int:year>/<str:term>/<str:test_type>/', StudentScoreListView.as_view(), name='student_score_list'),

    # 個別学生
    path('student_score_detail/<int:pk>/<int:year>/<str:term>/<str:test_type>/', StudentScoreDetailView.as_view(), name='student_score_detail'),


     #登録系
     #点数追加
    path('score/add',views.ScoreCreateView.as_view(),
         name='score_create'),
     #年・学期・時期（中間、期末）の追加
    path('test/create/',views.TestCreateView.as_view(),
         name='test_create'),
     #教科の追加
    path('subject/create/',views.SubjectCreateView.as_view(),
         name='subject_create'),
     #学生追加
    path('student/create/', views.StudentCreateView.as_view(), 
         name='student_create'),


     #削除系
     #テスト削除
    path('delete/test/', views.test_delete_list, 
          name='test_delete_list'),

    path('delete/test/<int:pk>/', views.test_delete,
           name='test_delete'),
    #学生削除
    path('delete/student/', views.student_delete_list,
           name='student_delete_list'), 

    path('delete/student/<int:pk>/', views.student_delete, 
          name='student_delete'),
    #点数削除
    path('delete/student_score/', views.student_score_delete_list, 
         name='student_score_delete_list'),
    path('delete/student_score/<int:pk>/', views.student_score_delete,
          name='student_score_delete'),
          
      # 教科削除一覧
    path('delete/subject/', views.subject_delete_list, name='subject_delete_list'),

    # 個別教科削除（POSTで削除）
    path('delete/subject/<int:pk>/', views.subject_delete, name='subject_delete'),


     #お問い合わせ用
    path('contact/',views.ContactView.as_view(),
          name='contact'),

]