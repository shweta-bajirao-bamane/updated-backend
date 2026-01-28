from django.contrib import admin

from exam.models import Exam



@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "provider", "is_active", "created_at")
    list_filter = ("provider", "is_active")
    search_fields = ("name", "provider")
    list_editable = ("is_active",)
    # list_per_page = 25