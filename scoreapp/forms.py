from django import forms
from .models import Score,Student,Subject,Test

class ScoreForm(forms.ModelForm):
    class Meta:
        model=Score
        fields=['student','test','subject','score']
        labels={
            'student':'名前',
            'test':'時期',
            'subject':'教科',
            'score':'点数',
        }
        
        widgets={
            'student': forms.Select(attrs={'class':'form-control'}),
            'test': forms.Select(attrs={'class':'form-control'}),
            'subject': forms.Select(attrs={'class':'form-control'}),
            'score': forms.NumberInput(attrs={'class':'form-control','step':0.01}),

        }

#テスト（年度・学期、テスト｛中間、期末など｝）の追加フォーム「管理画面以外の」
class TestForm(forms.ModelForm):
    class Meta:
        model=Test
        fields=['year','term','type']
        labels={
            'year':'年度',
            'term':'学期',
            'type':'テスト',
        }
        widgets={
            'year':forms.NumberInput(attrs={'class':'form-control','maxlength':4}),
            'term':forms.TextInput(attrs={'class':'form-control'}),
            'type':forms.TextInput(attrs={'class':'form-control'}),
        }
    def clean_year(self):
        year=self.cleaned_data['year']
        if year<1000 or year> 9999:
            raise forms.ValidationError('年度は４桁で入力してください。')
        return year
#教科を追加するフォーム用
class SubjectForm(forms.ModelForm):
    class Meta:
        model=Subject
        fields=['name']
        labels={'name':'教科名'}
        widgets={
            'name':forms.TextInput(attrs={'class':'form-control'}),
        }
#学生を追加するフォーム
class StudentForm(forms.ModelForm):
    class Meta:
        model=Student
        fields=['name','student_id']
        labels={'name':'名前','student_id':'学籍番号'}
        widgets={
            'name':forms.TextInput(attrs={'class':'form-control'}),
            'student_id':forms.NumberInput(attrs={'class':'form-control','maxlength':20}),
        }
    def clean_student_id(self):
        student_id=self.cleaned_data['student_id']
        if Student.objects.filter(student_id=student_id).exists():
            raise forms.ValidationError('この学籍番号はすでに登録されています。')
        return student_id

#お問い合わせ用フォーム
class ContactForm(forms.Form):
    name=forms.CharField(label='お名前')
    email=forms.EmailField(label='メールアドレス')
    title=forms.CharField(label='件名')
    message=forms.CharField(label='メッセージ',widget=forms.Textarea)

    def __ini__(self ,*args,**kwargs):
        super().__init__(*args,**kwargs)
        #名前フィールド
        self.fields['name'].widget_attrs['placeholder']= \
        'お名前を入力してください'
        self.fields['name'].widget_attrs['class']='form-control'
        #メールフィールド
        self.fields['email'].widget_attrs['placeholder']= \
        'メールアドレスを入力してください'
        self.fields['email'].widget_attrs['class']='form-control'
        #タイトルフィールド
        self.fields['title'].widget_attrs['placeholder']= \
        'タイトルを入力してください'
        self.fields['title'].widget_attrs['class']='form-control'
        #メッセージフィールド
        self.fields['message'].widget_attrs['placeholder']= \
        'メッセージを入力してください'
        self.fields['message'].widget_attrs['class']='form-control'


