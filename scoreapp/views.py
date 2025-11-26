from django.shortcuts import render, get_object_or_404, redirect

from django.views.generic import TemplateView,ListView ,DetailView,FormView
from .models import Test ,Score,Subject ,Student
from django.views.generic.edit import CreateView
from django.urls import reverse_lazy
from .forms import ScoreForm ,TestForm ,SubjectForm , StudentForm,ContactForm
from django.contrib import messages
from django.core.mail import EmailMessage

#削除系のページに使用



#トップページ
class IndexView(TemplateView):
    template_name = 'index.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # すべての年度（重複なし）
        context['year_list'] = Test.objects.values_list('year', flat=True).distinct().order_by('-year')
        
        # GETパラメータで選択された年度
        selected_year = self.request.GET.get('year')
        context['selected_year'] = selected_year
        
        return context

"""
検索系のビュー
"""
#学期一覧（年度選択後）
class SearchView(ListView):
    template_name = 'search_test.html'
    context_object_name = 'tests'  # ここは学期リストを渡す

    def get_queryset(self):
        year = self.request.GET.get('year')
        if year:
            # 選択された年度の学期一覧を重複なしで返す
            return Test.objects.filter(year=year).values_list('term', flat=True).distinct()
        else:
            return []

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        selected_year = self.request.GET.get('year')
        context['year'] = selected_year

        # すべての年度を取得してドロップダウンに表示
        context['year_list'] = Test.objects.values_list('year', flat=True).distinct().order_by('-year')
        return context
    
class TestTypeListView(ListView):
    template_name = 'test_type_list.html'
    context_object_name = 'test_types'

    def get_queryset(self):
        year = self.kwargs['year']
        term = self.kwargs['term']
        return Test.objects.filter(year=year, term=term).values_list('type', flat=True).distinct()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['year'] = self.kwargs['year']
        context['term'] = self.kwargs['term']
        return context

    

class StudentScoreListView(ListView):
    template_name = 'student_score_list.html'
    context_object_name = 'students'

    def get_queryset(self):
        year = self.kwargs['year']
        term = self.kwargs['term']
        test_type = self.kwargs['test_type']  # 必須パラメータにする

        tests = Test.objects.filter(year=year, term=term, type=test_type)
        students = list(Student.objects.all())

        for student in students:
            student.scores = {}
            scores = Score.objects.filter(student=student, test__in=tests)
            for score in scores:
                student.scores[score.subject.name] = score.score
        return students

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['year'] = self.kwargs['year']
        context['term'] = self.kwargs['term']
        context['test_type'] = self.kwargs['test_type']
        return context
 
        
#個別学生の点数詳細
class StudentScoreDetailView(DetailView):
    model = Student
    template_name = 'student_score_detail.html'
    context_object_name = 'student'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        student = self.get_object()
        year = self.kwargs['year']
        term = self.kwargs['term']
        test_type = self.kwargs['test_type']

        tests = Test.objects.filter(year=year, term=term, type=test_type)
        context['scores'] = Score.objects.filter(student=student, test__in=tests)
        context['year'] = year
        context['term'] = term
        context['test_type'] = test_type
        return context


"""
登録系のビュー
"""
#点数を登録用
class ScoreCreateView(CreateView):
    model=Score
    form_class=ScoreForm
    template_name='score_create.html'
    success_url=reverse_lazy('scoreapp:score_create')#登録後同じページに戻る

class TestCreateView(CreateView):
    model=Test
    form_class=TestForm
    template_name='test_create.html'
    success_url=reverse_lazy('scoreapp:index')

class SubjectCreateView(CreateView):
    model=Subject
    form_class=SubjectForm
    template_name='subject_create.html'
    success_url=reverse_lazy('scoreapp:index')

class StudentCreateView(CreateView):
    model=Student
    form_class=StudentForm
    template_name='student_create.html'
    success_url=reverse_lazy('scoreapp:student_create')


"""
削除ページビュー
"""
#テスト削除
def test_delete_list(request):
    year_list = Test.objects.values_list('year', flat=True).distinct().order_by('-year')
    selected_year = request.GET.get('year')
    selected_term = request.GET.get('term')
    selected_type = request.GET.get('type')

    context = {
        'year_list': year_list,
        'selected_year': selected_year,
        'selected_term': selected_term,
        'selected_type': selected_type,
    }

    # 年度選択後 → 学期リスト
    if selected_year:
        term_list = Test.objects.filter(year=selected_year).values_list('term', flat=True).distinct()
        context['term_list'] = term_list

    # 学期選択 → 種類リスト（type）
    if selected_year and selected_term:
        type_list = Test.objects.filter(year=selected_year, term=selected_term).values_list('type', flat=True).distinct()
        context['type_list'] = type_list

    # 年度・学期・種類がすべて選択されたらテスト一覧表示
    tests = None
    if selected_year and selected_term and selected_type:
        tests = Test.objects.filter(
            year=selected_year,
            term=selected_term,
            type=selected_type
        ).order_by('id')  # Test単位で取得

    context['tests'] = tests
    return render(request, 'test_delete_list.html', context)



def test_delete(request, pk):
    test = get_object_or_404(Test, pk=pk)
    if request.method == 'POST':
        test.delete()
        #削除メッセージ
        messages.success(request, f"{test} を削除しました。")
    return redirect('scoreapp:test_delete_list')

# 教科一覧と削除ボタン
def subject_delete_list(request):
    subjects = Subject.objects.all().order_by('name')
    return render(request, 'subject_delete_list.html', {'subjects': subjects})

# 個別削除
def subject_delete(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    if request.method == 'POST':
        subject.delete()
        messages.success(request, f"{subject.name} を削除しました。")
        return redirect('scoreapp:subject_delete_list')
    return redirect('scoreapp:subject_delete_list')

#学生削除
def student_delete_list(request):
    students=Student.objects.all().order_by('name')
    return render(request,'student_delete_list.html',{'students':students})


def student_delete(request,pk):
    student=get_object_or_404(Student,pk=pk)
    if request.method=='POST':
        student.delete()
        return redirect('scoreapp:student_delete_list')
    return redirect('scoreapp:student_delete_list')

#点数削除
def student_score_delete_list(request):
    students = Student.objects.all().order_by('name')
    selected_student_id = request.GET.get('student')

    context = {
        'students': students,
        'selected_student_id': selected_student_id,
    }

    # 学生が選択されている場合、点数リストを取得
    if selected_student_id:
        student = get_object_or_404(Student, pk=selected_student_id)
        scores = Score.objects.filter(student=student).select_related('subject', 'test')
        context['scores'] = scores
        context['selected_student'] = student

    return render(request, 'student_score_delete_list.html', context)

def student_score_delete(request, pk):
    score = get_object_or_404(Score, pk=pk)
    if request.method == 'POST':
        score.delete()
        messages.success(request, f"{score.subject.name} の点数を削除しました")
    return redirect('scoreapp:student_score_delete_list')



"""
お問い合わせ用のビュー
"""
class ContactView(FormView):
    template_name='contact.html'
    form_class=ContactForm
    success_url=reverse_lazy('scoreapp:contact')
    
    def form_valid(self, form):
        name=form.cleaned_data['name']
        email=form.cleaned_data['email']
        title=form.cleaned_data['title']
        message=form.cleaned_data['message']
        #メールのタイトルの書式設定
        subject='お問い合わせ:{}'.format(title)
        #フォームの入力データの書式設定
        message=\
        '送信者名:{0}\nメールアドレス:{1}\n タイトル{2}\n メッセージ:\n{3}'\
        .format(name,email,title,message)
        #メールの送信元のアドレス
        from_email='kmm2559338@stu.o-hara.ac.jp'
        to_list=['kmm2559338@stu.o-hara.ac.jp']
        message=EmailMessage(
            subject=subject,
            body=message,
            from_email=from_email,
            to=to_list,
        )
        message.send()
        messages.success(
            self.request,'お問い合わせは正常に送信されました。'
        )
        return super().form_valid(form)
    

