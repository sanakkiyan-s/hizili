# Project - Hizli
## Table of Contents
1. [Project Description](#project-description)
2. [Tech Stack](#tech-stack)
3. [Prerequisites](#prerequisites)
4. [Configuration](#configuration)
5. [Installation](#installation)
6. [Project Structure](#project-structure)
7. [Features](#features)
8. [Contributing](#contributing)
9. [Known Issues](#known-issues)
10. [References](#references)

## Project Description
Hizli is a delivery app for tea and snacks, designed to support the [Tea-Boy](https://www.teaboyfranchise.com/our-story) team. The project helps manage daily operations such as:

- Customer Management: Keep track of customers and their details.

- Order Management: Handle orders from placement to delivery.

- Team Coordination: Assign and monitor tasks for the delivery team.

- Reporting: Track performance metrics and basic analytics.

The main goal is to organize and manage delivery operations efficiently.

## Tech Stack
- **Frontend:** React 18, MUI
- **Backend:** Django 5.0.1, Python 3.11.3
- **Database:** PostgreSQL 15
- **Tools:** Docker 24, Postman

## Prerequisites

Before running the project, make sure you have the following installed on your system:

### Frontend
- **Node.js** >= 18
- **npm** >= 9

### Backend
- **Python** 3.11.3
- **Django** 5.0.1
- **PostgreSQL** 15

### Tools (Optional but Recommended)
- **Docker** 24 (for containerized setup)
- **Postman** (for testing APIs)

### Before gonna start the Backend server

1. **Local PostgreSQL Database**
   - Create a local PostgreSQL database.
   - Ensure you have the credentials ready to configure in `.env`.

2. **Media Storage (AWS S3)**
   - We use **AWS S3** for media storage.
   - Make sure you have valid S3 bucket credentials.

3. **Authentication (Keycloak)**
   - We use **[Keycloak](https://www.keycloak.org/)** for authentication.
   - If you are not familiar with Keycloak, please learn it first.
   - Set up Keycloak using this repo: [hizli-keycloak](https://github.com/Cyces-Innovation-Labs/hizli-keycloak).
   - After setup, configure the required environment variables in `.env`.

4. **Payment Integration (Razorpay)**
   - We use **Razorpay** for payments.
   - **Staging Environment:** Use the test key (no real money involved).
   - **Production Environment:** Use the real key.
   - Ensure you have credentials for both environments.

5. **Rider Management (uEngage)**
   - We use **[uEngage](https://www.uengage.in/)** for rider management and assignment.
   - Ensure you have valid credentials.

6. **WhatsApp Messaging (Gallabox)**
   - We use **[Gallabox](https://gallabox.com/)** for WhatsApp integration.
   - Ensure you have valid credentials.

## Installation
>   Before running this project, you need to start Keycloak, which is used as the authentication microservice. You can set up Keycloak by following the instructions at [Hizli-keycloak](https://github.com/Cyces-Innovation-Labs/hizli-keycloak).
### 1. Local Setup Using Docker
- Make sure Docker 24 is installed and running.

    **Windows / Ubuntu:**
    ```bash
    docker ps
    ```
- Clone the repository
    ```bash
    git clone https://github.com/Cyces-Innovation-Labs/hizli-backend.git
    cd hizli-backend
    ```
- Setup Environment Variables
    Copy the example environment file:
    ```bash
    cp .env.example .env
    ```
    Make sure you have created a **local PostgreSQL database** matching your `.env` configuration

- Start the Docker containers:
    ```bash
    docker compose -f docker/deployment/staging-app.yml up --build
    ```
> The backend API will now be running at: `http://localhost:8001`
### 2. Local Setup (Without Docker)

```bash
# 1. Navigate to backend folder
git clone https://github.com/Cyces-Innovation-Labs/hizli-backend.git
cd hizli-backend

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Make sure local PostgreSQL database is created and configured in .env

# 6. Apply migrations
python manage.py migrate

# 7. (Optional) Create superuser
python manage.py createsuperuser

# 8. Start backend server
python manage.py runserver 8001
```
> Note: The backend server is started on port 8001 to allow Keycloak to run on port 8000.

### Swagger

Initially, we used Swagger for API documentation. Later, mobile app developers preferred using Postman for testing and development. However, if any frontend developer needs updated Swagger documentation in the future, you can regenerate the Swagger YAML file with the following command:

```bash
python manage.py spectacular --generator apps.common.swagger.views.MobileSchemaGenerator > schema.yaml
```

## Configuration

1. **Referral Bonus**
   - Variable: `REFERRAL_BONUS`
   - Defines how much a user earns when they refer others.
   - Note: The referred person must place **at least one order** for the bonus to apply.

2. **Maximum Redeemable Coins**
   - Variable: `MAX_REDEEMABLE_COINS`
   - Defines the maximum coins a user can spend per order.
   - Example: If a user has 100 coins and the variable is 50, they can only redeem **50 coins** in that order.

3. **Kitchen Delivery Radius**
   - Variable: `RADIUS_KM`
   - Defines the delivery radius (in kilometers) that the kitchen will cover.

## Project Structure
```bash
hizli-backend/
┣ .well-known/                 # SSL certificates / domain verification files
┣ apps/                        # Core application modules (feature-based)
┃ ┣ access/                    # Authentication & access control
┃ ┣ administration/            # Admin dashboard & staff tools
┃ ┣ common/                    # Shared utilities & helpers
┃ ┣ customer/                  # Customer-related features & APIs
┃ ┣ inventory/                 # Inventory & stock management
┃ ┣ kitchen/                   # Kitchen operations & management
┃ ┣ mobile_api/                # APIs for mobile apps
┃ ┣ notification/              # Notifications (email, SMS, push)
┃ ┣ order/                     # Order creation, tracking & management
┃ ┣ reward/                    # Rewards, coins & referral logic
┃ ┣ tealivery/                  # Delivery service logic
┃ ┣ templates/                 # HTML templates (Django)
┃ ┣ uengage/                   # Rider management (uEngage integration)
┃ ┗ websocket/                 # Real-time updates via WebSockets
┣ config/                      # Project configuration & entry points
┃ ┣ settings/                  # Environment-specific settings
┃ ┣ asgi.py                    # ASGI entry point
┃ ┣ celery_app.py              # Celery config for async tasks
┃ ┣ spectacular_extensions.py  # API schema customization
┃ ┣ urls.py                    # Project-level URL routes
┃ ┣ wsgi.py                    # WSGI entry point
┃ ┗ __init__.py
┣ docker/                      # Docker configuration
┃ ┗ deployment/                # Deployment-related docker files
┣ scripts/                     # Utility scripts
┃ ┗ deployment/                # Deployment scripts (CI/CD, automation)
┣ .dockerignore                # Ignore rules for Docker builds
┣ .env.example                 # Example environment variables
┣ .gitattributes               # Git attributes (line endings, etc.)
┣ .gitignore                   # Git ignore rules
┣ docker_error_log.log         # Log file for Docker errors
┣ google-services.json         # Firebase/Google services config
┣ manage.py                    # Django management script
┣ pyproject.toml               # Python project metadata & dependencies
┣ README.md                    # Project documentation
┣ requirements-dev.txt         # Development dependencies
┣ requirements.txt             # Production dependencies
┣ schema.yaml                  # Swagger schema definition
┣ setup.cfg                    # Config for linters, formatters, tools
```
### **Highlights**

- **apps/** → The heart of the project, divided into modular apps by feature (customers, orders, rewards, etc.).
- **config/** → Core configuration, entry points, and settings for Django, Celery, and API schemas.
- **docker/** & **scripts/** → Containerization and deployment-related files.
- **requirements.txt** & **requirements-dev.txt** → Dependency management for production and development.
- **.env.example** → Template for environment variables, ensures consistent setup across environments.
- **schema.yaml** → Defines the API contract (useful for API docs and integrations).

## Features
- **Authentication & Access Control (apps/access)**
  - Secure login and role-based access using **Keycloak**.
  - Token-based authentication for APIs.

- **Customer Management (apps/customer)**
  - User profile handling.
  - Address management.
  - Referral system integration.

- **Order Management (apps/order)**
  - Place, track, and manage customer orders.
  - Real-time status updates via WebSockets.

- **Kitchen Management (apps/kitchen)**
  - Handle kitchen operations and menus.
  - Define delivery radius using `RADIUS_KM`.

- **Inventory Management (apps/inventory)**
  - Manage stock and availability of items.

- **Rewards & Referrals (apps/reward)**
  - `REFERRAL_BONUS` for successful referrals.
  - `MAX_REDEEMABLE_COINS` to limit coin redemption per order.

- **Payment Integration (apps/payments inside order)**
  - Integrated with **Razorpay**.
  - Supports test mode (staging) and live transactions (production).

- **Rider Management (apps/uengage)**
  - Rider assignment and tracking via **uEngage**.

- **Notifications (apps/notification)**
  - WhatsApp integration using **Gallabox**.
  - Email/SMS notifications.

- **Administration (apps/administration)**
  - Tools for staff and admins.
  - Order and user management dashboards.

- **Mobile API (apps/mobile_api)**
  - Optimized APIs for mobile applications.

- **Real-Time Updates (apps/websocket)**
  - WebSocket-based live order status and kitchen activity monitoring.

- **Common Utilities (apps/common)**
  - Reusable utilities and helpers across the project.
## Known Issues

The following are current limitations or areas that need improvement:

1. **Rider Management (uEngage)**
   - Customers are not fully satisfied with the current **uEngage** integration for delivery.
   - Plan: Build our own in-house delivery app to manage riders and deliveries more effectively.

2. **Dashboard Accuracy**
   - Some dashboards may not show fully accurate data.
   - Plan: Validate calculations and ensure data consistency across all dashboards.

3. **(Open Slot for Future Issues)**
   - Add any newly identified issues here for tracking.
## References

This project integrates with several third-party services.
Below are the official references and documentation links:

- **[Keycloak](https://www.keycloak.org/)** → Authentication and access management
- **[Razorpay](https://razorpay.com/docs/)** → Payment gateway (staging & production keys)
- **[uEngage](https://www.uengage.in/)** → Rider management and delivery assignment
- **[Gallabox](https://gallabox.com/)** → WhatsApp messaging integration
- **[MSG91](https://msg91.com/)** → SMS/OTP messaging service
- **[AWS S3](https://docs.aws.amazon.com/s3/index.html)** → Media storage for uploads

---
 Make sure you have valid credentials for each service before running the backend in staging or production environments.
## Contributing

If you are going to contribute, make sure you have read all the details above.
We wish you all the best to shine in this wonderful project ✨
