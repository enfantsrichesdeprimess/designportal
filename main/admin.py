from django.contrib import admin
from .models import Category, Application


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'category', 'status', 'created_at')
    list_filter = ('status', 'category', 'created_at')
    search_fields = ('title', 'user__username', 'description')
    readonly_fields = ('created_at',)

    fieldsets = (
        ('Основная информация', {
            'fields': ('title', 'description', 'category', 'user', 'status')
        }),
        ('Изображения', {
            'fields': ('image', 'design_image')
        }),
        ('Комментарии', {
            'fields': ('admin_comment',)
        }),
        ('Даты', {
            'fields': ('created_at',)
        }),
    )
