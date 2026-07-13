# Bristol Food Network

A Django web application for a local food marketplace. Customers can register, browse products, add items to a cart, place orders, and track order status. Producers can register, manage their producer profile, create and update products, view incoming orders, and update order status.

## Tech Stack

- Python 3.12
- Django 4.2.7
- SQLite
- Docker and Docker Compose
- Gunicorn
- WhiteNoise for static files
- Bootstrap-based templates

## Main Features

- Customer and producer registration
- Username or email login
- Product browsing, search, category filtering, and organic filtering
- Product detail pages
- Producer product management
- Shopping cart and checkout
- Customer order history and order detail pages
- Producer incoming order management
- Recurring orders
- Fresh Saver Deals for discounted products
- Notifications for order, product, recurring order, and payment actions
- Payment flow placeholder pages
- Automated Django tests

## Project Structure

```text
bristol-food-network/
|-- accounts/          # User registration, login, profile, and account forms
|-- config/            # Django settings, root URLs, WSGI/ASGI config
|-- core/              # Home page, contact page, shared utilities/context
|-- notifications/     # User notifications
|-- orders/            # Cart, checkout, orders, suborders, recurring orders
|-- payments/          # Payment page and payment status views
|-- products/          # Categories, producers, products, producer product tools
|-- reviews/           # Product review model/basic review route
|-- static/            # Source static files
|-- staticfiles/       # Collected static files
|-- templates/         # Django HTML templates
|-- docker-compose.yml
|-- Dockerfile
|-- manage.py
`-- requirements.txt
```

## Prerequisites

Install these before running the project:

- Docker Desktop
- Git, if cloning from a repository

If running without Docker, install:

- Python 3.12
- pip
- virtualenv or venv

Docker is the recommended setup for this project.

## Run With Docker

From the project root, run:

```powershell
docker compose up --build
```

The application will be available at:

```text
http://localhost:8000/
```

The Docker command runs migrations automatically before starting Gunicorn.

## Stop The Project

```powershell
docker compose down
```

## Run Migrations Manually

If you need to run migrations manually:

```powershell
docker compose run --rm web python manage.py migrate
```

Or, if the container is already running:

```powershell
docker compose exec web python manage.py migrate
```

## Create A Fresh Database

This project uses SQLite:

```text
db.sqlite3
```

To reset the database safely, first stop Docker:

```powershell
docker compose down
```

Then rename the existing database, if it exists:

```powershell
ren db.sqlite3 db_old.sqlite3
```

Start the project again:

```powershell
docker compose up --build
```

Django will create a new database and run migrations.

## Add Initial Categories

After creating a fresh database, product categories may be empty. Add common categories with:

```powershell
docker compose exec web python manage.py shell -c "from products.models import Category; Category.objects.get_or_create(name='Bakery', slug='bakery', defaults={'description':'Bread, cakes, and baked goods'}); Category.objects.get_or_create(name='Meat', slug='meat', defaults={'description':'Fresh local meat products'}); Category.objects.get_or_create(name='Vegetables', slug='vegetables', defaults={'description':'Fresh local vegetables'}); Category.objects.get_or_create(name='Fruits', slug='fruits', defaults={'description':'Fresh local fruits'}); Category.objects.get_or_create(name='Dairy', slug='dairy', defaults={'description':'Milk, cheese, yoghurt, and dairy products'}); print('Categories created')"
```

Check categories:

```powershell
docker compose exec web python manage.py shell -c "from products.models import Category; print(list(Category.objects.values('id','name','slug')))"
```

## User Workflow

1. Open `http://localhost:8000/`.
2. Register a customer account.
3. Register a producer account.
4. Login as the producer and go to `My Products`.
5. Add products.
6. Login as the customer.
7. Browse products, add items to cart, and checkout.
8. Login as the producer to view incoming orders and update order status.
9. Check notifications from the notification icon in the header.

## Run Tests

Run all tests:

```powershell
docker compose run --rm web python manage.py test
```

Run one app's tests:

```powershell
docker compose run --rm web python manage.py test accounts
```

Run a specific test class:

```powershell
docker compose run --rm web python manage.py test accounts.tests.AccountTests
```

Django creates a temporary test database when tests run. Test data does not affect the normal `db.sqlite3` database.

To keep the test database between test runs:

```powershell
docker compose run --rm web python manage.py test --keepdb
```

## Useful Django Commands

Check the project:

```powershell
docker compose run --rm web python manage.py check
```

Open Django shell:

```powershell
docker compose exec web python manage.py shell
```

Collect static files:

```powershell
docker compose run --rm web python manage.py collectstatic --noinput
```

## Notes

- The current database is SQLite.
- Django admin is not part of the current application flow.
- Producer product management is handled through the front-end `My Products` pages.
- The root `test_django.py` file is an environment/import check, not the main Django test runner.
- Use `manage.py test` to run the actual Django test suite.
