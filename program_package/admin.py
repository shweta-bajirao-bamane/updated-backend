from django.contrib import admin

from program_package.models import Package, Program

@admin.register(Program)
class ProgramAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'is_active', 'created_at', 'updated_at')
    list_filter = ('is_active', 'created_at')
    search_fields = ('name', 'description')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
    
@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "program", "price", "is_active", "created_at")
    list_filter = ("program", "is_active")
    search_fields = ("name", "program__name")
    list_editable = ("is_active",)
    readonly_fields = ("created_at", "updated_at")
