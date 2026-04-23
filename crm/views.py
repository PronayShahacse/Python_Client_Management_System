from decimal import Decimal

from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from .models import Client, Invoice, InvoiceItem, Project


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'crm/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        invoices = Invoice.objects.prefetch_related('items', 'client', 'project')
        earnings = sum((invoice.total_amount for invoice in invoices), Decimal('0.00'))
        context.update(
            {
                'client_count': Client.objects.count(),
                'project_count': Project.objects.count(),
                'invoice_count': invoices.count(),
                'earnings': earnings,
                'recent_clients': Client.objects.order_by('-created_at')[:5],
                'recent_projects': Project.objects.select_related('client').order_by('-created_at')[:6],
                'recent_invoices': invoices[:5],
                'project_status_summary': Project.objects.values('status').annotate(total=Count('id')),
            }
        )
        return context


class StyledFormMixin:
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        for field in form.fields.values():
            existing = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = f'{existing} form-control'.strip()
            field.widget.attrs.setdefault('placeholder', field.label)
        return form


class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = 'crm/client_list.html'
    context_object_name = 'clients'


class ClientCreateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, CreateView):
    model = Client
    fields = ['name', 'company', 'email', 'phone', 'address']
    template_name = 'crm/form.html'
    success_message = 'Client created successfully.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Client'
        context['submit_label'] = 'Save Client'
        return context


class ClientUpdateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, UpdateView):
    model = Client
    fields = ['name', 'company', 'email', 'phone', 'address']
    template_name = 'crm/form.html'
    success_message = 'Client updated successfully.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Client'
        context['submit_label'] = 'Update Client'
        return context


class ClientDeleteView(LoginRequiredMixin, DeleteView):
    model = Client
    template_name = 'crm/confirm_delete.html'
    success_url = reverse_lazy('client-list')


class ProjectListView(LoginRequiredMixin, ListView):
    model = Project
    template_name = 'crm/project_list.html'
    context_object_name = 'projects'
    queryset = Project.objects.select_related('client')


class ProjectCreateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, CreateView):
    model = Project
    fields = ['client', 'name', 'status', 'budget', 'due_date', 'description']
    template_name = 'crm/form.html'
    success_message = 'Project created successfully.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Project'
        context['submit_label'] = 'Save Project'
        return context


class ProjectUpdateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, UpdateView):
    model = Project
    fields = ['client', 'name', 'status', 'budget', 'due_date', 'description']
    template_name = 'crm/form.html'
    success_message = 'Project updated successfully.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Project'
        context['submit_label'] = 'Update Project'
        return context


class ProjectDeleteView(LoginRequiredMixin, DeleteView):
    model = Project
    template_name = 'crm/confirm_delete.html'
    success_url = reverse_lazy('project-list')


class InvoiceListView(LoginRequiredMixin, ListView):
    model = Invoice
    template_name = 'crm/invoice_list.html'
    context_object_name = 'invoices'
    queryset = Invoice.objects.select_related('client', 'project').prefetch_related('items')


class InvoiceCreateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, CreateView):
    model = Invoice
    fields = ['client', 'project', 'invoice_number', 'issue_date', 'due_date', 'notes']
    template_name = 'crm/form.html'
    success_message = 'Invoice created successfully.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Create Invoice'
        context['submit_label'] = 'Create Invoice'
        return context


class InvoiceUpdateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, UpdateView):
    model = Invoice
    fields = ['client', 'project', 'invoice_number', 'issue_date', 'due_date', 'notes']
    template_name = 'crm/form.html'
    success_message = 'Invoice updated successfully.'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Invoice'
        context['submit_label'] = 'Update Invoice'
        return context


class InvoiceDeleteView(LoginRequiredMixin, DeleteView):
    model = Invoice
    template_name = 'crm/confirm_delete.html'
    success_url = reverse_lazy('invoice-list')


class InvoiceDetailView(LoginRequiredMixin, DetailView):
    model = Invoice
    template_name = 'crm/invoice_detail.html'
    queryset = Invoice.objects.select_related('client', 'project').prefetch_related('items')


class InvoiceItemCreateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, CreateView):
    model = InvoiceItem
    fields = ['description', 'quantity', 'unit_price']
    template_name = 'crm/form.html'
    success_message = 'Invoice item added.'

    def form_valid(self, form):
        form.instance.invoice = Invoice.objects.get(pk=self.kwargs['invoice_pk'])
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('invoice-detail', kwargs={'pk': self.kwargs['invoice_pk']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Add Invoice Item'
        context['submit_label'] = 'Add Item'
        return context


class InvoiceItemUpdateView(LoginRequiredMixin, SuccessMessageMixin, StyledFormMixin, UpdateView):
    model = InvoiceItem
    fields = ['description', 'quantity', 'unit_price']
    template_name = 'crm/form.html'
    success_message = 'Invoice item updated.'

    def get_success_url(self):
        return reverse_lazy('invoice-detail', kwargs={'pk': self.object.invoice_id})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['page_title'] = 'Edit Invoice Item'
        context['submit_label'] = 'Update Item'
        return context


class InvoiceItemDeleteView(LoginRequiredMixin, DeleteView):
    model = InvoiceItem
    template_name = 'crm/confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy('invoice-detail', kwargs={'pk': self.object.invoice_id})
