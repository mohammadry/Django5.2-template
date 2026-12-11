from django.views.generic import TemplateView, CreateView
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy

from .forms import ContactForm


# Create your views here.
class IndexView(TemplateView):
    template_name = "website/index.html"


class ContactView(SuccessMessageMixin, CreateView):
    template_name = "website/contact.html"
    form_class = ContactForm
    success_url = reverse_lazy("website:contact")
    success_message = "Your message was sent successfully."


class AboutView(TemplateView):
    template_name = "website/about.html"
