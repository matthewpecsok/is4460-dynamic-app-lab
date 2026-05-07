from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from .forms import OrderForm
from .models import Order, Product


class HomePageView(TemplateView):
	template_name = "shop/home.html"

	def get_context_data(self, **kwargs):
		context = super().get_context_data(**kwargs)
		context["products"] = Product.objects.order_by("name")
		context["orders"] = Order.objects.order_by("-created_at")[:5]
		return context


class ProductListView(ListView):
	model = Product
	context_object_name = "products"


class ProductDetailView(DetailView):
	model = Product


class ProductCreateView(CreateView):
	model = Product
	fields = ["name", "description", "price", "in_stock"]


class ProductUpdateView(UpdateView):
	model = Product
	fields = ["name", "description", "price", "in_stock"]


class ProductDeleteView(DeleteView):
	model = Product
	success_url = reverse_lazy("product_list")


class OrderListView(ListView):
	model = Order
	context_object_name = "orders"


class OrderDetailView(DetailView):
	model = Order


class OrderCreateView(CreateView):
	model = Order
	form_class = OrderForm


class OrderUpdateView(UpdateView):
	model = Order
	form_class = OrderForm


class OrderDeleteView(DeleteView):
	model = Order
	success_url = reverse_lazy("order_list")
