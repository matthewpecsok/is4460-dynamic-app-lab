from django.test import TestCase
from django.urls import reverse

from .models import Order, Product


class HomePageTests(TestCase):
	def test_homepage_loads(self):
		response = self.client.get(reverse("home"))

		self.assertEqual(response.status_code, 200)
		self.assertTemplateUsed(response, "shop/home.html")


class ProductCRUDTests(TestCase):
	def setUp(self):
		self.product = Product.objects.create(
			name="Rose Bouquet",
			description="A dozen red roses.",
			price="39.99",
			in_stock=True,
		)

	def test_create_product(self):
		response = self.client.post(
			reverse("product_create"),
			{
				"name": "Sunflower Bundle",
				"description": "Bright yellow sunflowers.",
				"price": "24.50",
				"in_stock": True,
			},
		)

		self.assertEqual(response.status_code, 302)
		self.assertEqual(Product.objects.count(), 2)
		created_product = Product.objects.get(name="Sunflower Bundle")
		self.assertRedirects(response, reverse("product_detail", kwargs={"pk": created_product.pk}))

	def test_list_products(self):
		response = self.client.get(reverse("product_list"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "Rose Bouquet")

	def test_retrieve_product_detail(self):
		response = self.client.get(reverse("product_detail", kwargs={"pk": self.product.pk}))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "A dozen red roses.")

	def test_update_product(self):
		response = self.client.post(
			reverse("product_update", kwargs={"pk": self.product.pk}),
			{
				"name": "Rose Bouquet Deluxe",
				"description": "Two dozen red roses.",
				"price": "59.99",
				"in_stock": False,
			},
		)

		self.assertEqual(response.status_code, 302)
		self.product.refresh_from_db()
		self.assertEqual(self.product.name, "Rose Bouquet Deluxe")
		self.assertEqual(str(self.product.price), "59.99")
		self.assertFalse(self.product.in_stock)

	def test_delete_product(self):
		response = self.client.post(reverse("product_delete", kwargs={"pk": self.product.pk}))

		self.assertEqual(response.status_code, 302)
		self.assertRedirects(response, reverse("product_list"))
		self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())


class OrderCRUDTests(TestCase):
	def setUp(self):
		self.product_one = Product.objects.create(
			name="Tulip Bunch",
			description="Mixed color tulips.",
			price="19.99",
			in_stock=True,
		)
		self.product_two = Product.objects.create(
			name="Lily Arrangement",
			description="White lilies in a glass vase.",
			price="29.99",
			in_stock=True,
		)
		self.order = Order.objects.create(customer_name="Alice")
		self.order.products.add(self.product_one)

	def test_create_order_with_multiple_products(self):
		response = self.client.post(
			reverse("order_create"),
			{
				"customer_name": "Bob",
				"products": [self.product_one.pk, self.product_two.pk],
			},
		)

		self.assertEqual(response.status_code, 302)
		self.assertEqual(Order.objects.count(), 2)
		created_order = Order.objects.get(customer_name="Bob")
		self.assertEqual(created_order.products.count(), 2)
		self.assertRedirects(response, reverse("order_detail", kwargs={"pk": created_order.pk}))

	def test_list_orders(self):
		response = self.client.get(reverse("order_list"))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "Alice")

	def test_retrieve_order_detail(self):
		response = self.client.get(reverse("order_detail", kwargs={"pk": self.order.pk}))

		self.assertEqual(response.status_code, 200)
		self.assertContains(response, "Tulip Bunch")

	def test_update_order_products(self):
		response = self.client.post(
			reverse("order_update", kwargs={"pk": self.order.pk}),
			{
				"customer_name": "Alice Cooper",
				"products": [self.product_two.pk],
			},
		)

		self.assertEqual(response.status_code, 302)
		self.order.refresh_from_db()
		self.assertEqual(self.order.customer_name, "Alice Cooper")
		self.assertEqual(list(self.order.products.values_list("pk", flat=True)), [self.product_two.pk])

	def test_delete_order(self):
		response = self.client.post(reverse("order_delete", kwargs={"pk": self.order.pk}))

		self.assertEqual(response.status_code, 302)
		self.assertRedirects(response, reverse("order_list"))
		self.assertFalse(Order.objects.filter(pk=self.order.pk).exists())

