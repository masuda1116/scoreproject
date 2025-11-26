from django.contrib import admin

#Student,Suject,Scoreをインポート

from .models import Student, Subject,Score,Test

#管理サイトに登録
admin.site.register(Student)
admin.site.register(Subject)
admin.site.register(Score)
admin.site.register(Test)