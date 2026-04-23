from django.contrib import admin

from .models import Client, Invoice, InvoiceItem, Project


class InvoiceItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('company', 'name', 'email', 'phone', 'created_at')
    search_fields = ('company', 'name', 'email')


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'status', 'budget', 'due_date')
    list_filter = ('status',)
    search_fields = ('name', 'client__company', 'client__name')


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ('invoice_number', 'client', 'project', 'issue_date', 'due_date')
    search_fields = ('invoice_number', 'client__company', 'client__name')
    inlines = [InvoiceItemInline]
