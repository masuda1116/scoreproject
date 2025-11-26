from django.db import models

from django.contrib.auth.models import User

#あとでテストクラスを書く予定


class Student(models.Model):
    """学生情報管理のテーブル
    name:名前
    student_id:学籍番号
    #unique:重複なしにするため使用
    def __str__:管理画面のときなどに文字列として表記するために
    """
    name=models.CharField(max_length=100)
    student_id=models.CharField(max_length=20, unique=True)

    #動的に追加する属性を宣言（型安全）
    scores:dict={} #student.scoreを方として認識させる

    def __str__(self):
        return self.name

class Subject(models.Model):
    """教科情報管理のテーブル
    name:教科名（数学、国語）
    """
    name=models.CharField(max_length=50)
    def __str__(self):
        return self.name
    
class Test(models.Model):
    """テスト管理テーブル
    年度や学期、期末・中間を記入する
    year:例 2025
    term:1学期、2学期など
    type:中間・期末など
    """
    year=models.IntegerField()
    term=models.CharField(max_length=20)
    type=models.CharField(max_length=20)
    created_by=models.ForeignKey(User,on_delete=models.SET_NULL,null=True,blank=True)

    class Meta:
        unique_together=('year','term','type')

    def __str__(self):#例　2025年 1学期 中間
        return f'{self.year}年 {self.term} {self.type}'
    

class Score(models.Model):
    """点数を学生、教科ごとに記録するテーブル
    on_delete:学生や教科が消されると点数も消える
    DecimalField:数値フィールドの一つ小数点まで出す
    max_digits:小数点を含めた保持できる桁数
    decimal_places:小数点以下の桁数
    同じ教科に重複がないように
    """
    student=models.ForeignKey(Student,on_delete=models.CASCADE)
    subject=models.ForeignKey(Subject,on_delete=models.CASCADE)
    test=models.ForeignKey(Test,on_delete=models.CASCADE)
    score=models.DecimalField(max_digits=5,decimal_places=2)
    
    class Meta:
        unique_together=('student','subject','test')

    def __str__(self):
        return f'{self.student.name} - {self.subject.name}:{self.score}'