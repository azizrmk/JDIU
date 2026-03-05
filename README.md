# 🚀 Laravel API Starter Kit with SSO & CRUD Generator

> **Version:** 2.2.1
> **Laravel:** 11.x
> **Database:** PostgreSQL
> **PHP:** 8.2+

A production-ready Laravel API starter kit with **Single Sign-On (SSO)** integration, **CRUD Generator**, and **Repository Pattern** best practices.

---

## 📚 **Table of Contents**

1. [Features](#features)
2. [Requirements](#requirements)
3. [Installation](#installation)
4. [Quick Start](#quick-start)
5. [CRUD Generator](#crud-generator)
6. [SSO Integration](#sso-integration)
7. [Project Structure](#project-structure)
8. [Documentation](#documentation)
9. [Best Practices](#best-practices)
10. [Contributing](#contributing)

---

## ✨ **Features**

### 🎯 **Core Features**
- ✅ **SSO Integration** - Single Sign-On with permission-based access control
- ✅ **CRUD Generator** - Auto-generate complete CRUD with single command
- ✅ **Repository Pattern** - Clean separation of concerns
- ✅ **Service Layer** - Business logic isolation
- ✅ **PostgreSQL Full-Text Search** - Optimized search with tsvector + GIN index
- ✅ **Soft Deletes** - Safe deletion with restore & force delete
- ✅ **API Resources** - Consistent JSON response format
- ✅ **Request Validation** - Automatic form validation
- ✅ **Rate Limiting** - Built-in API rate limiting
- ✅ **Health Check** - API health monitoring endpoints
- ✅ **Audit Logging** - Track user activities

### 🛠️ **Developer Experience**
- ✅ **Artisan Commands** - `make:crud`, `make:repository`, `make:service`
- ✅ **Auto-binding** - Automatic repository interface binding
- ✅ **PSR-12** - Follow Laravel coding standards
- ✅ **Type Safety** - Full PHP 8.2+ type hints
- ✅ **Middleware** - SSO auth, role-based access, rate limiting

---

## 📋 **Requirements**

- **PHP:** >= 8.2
- **Laravel:** 11.x
- **Database:** PostgreSQL 14+
- **Composer:** Latest
- **Redis:** (Optional, for cache & sessions)

---

## 🚀 **Installation**

### 1. Clone Repository

```bash
git clone <your-repo-url>
cd <project-name>
```

### 2. Install Dependencies

```bash
composer install
```

### 3. Environment Setup

```bash
cp .env.example .env
php artisan key:generate
```

### 4. Configure Database

Edit `.env`:

```env
DB_CONNECTION=pgsql
DB_HOST=127.0.0.1
DB_PORT=5432
DB_DATABASE=your_database
DB_USERNAME=your_username
DB_PASSWORD=your_password
```

### 5. Configure SSO

Edit `.env`:

```env
# SSO Configuration
SSO_BASE_URL=https://sso.example.com
SSO_CLIENT_ID=your_client_id
SSO_CLIENT_SECRET=your_client_secret
SSO_REDIRECT_URI=http://localhost:8000/api/sso/callback
SSO_NAME_APP=your_app_name

# Cache (Required for SSO session)
CACHE_STORE=redis
SESSION_DRIVER=redis
```

### 6. Run Migrations

```bash
php artisan migrate
```

### 7. Start Development Server

```bash
php artisan serve
```

Your API is now running at `http://localhost:8000`

---

## ⚡ **Quick Start**

### 1. Test SSO Login

Visit: `http://localhost:8000/api/sso/login`

After successful login, you'll receive a session token.

### 2. Test API Health

```bash
curl -H "Authorization: Bearer YOUR_SESSION_TOKEN" \
  http://localhost:8000/api/v1/health
```

### 3. Generate Your First CRUD

```bash
php artisan make:crud Product --all --sso --fulltext
```

This creates:
- ✅ Model, Repository, Service, Controller
- ✅ Requests (Store & Update validation)
- ✅ Resource (JSON transformation)
- ✅ Migration, Factory, Tests

---

## 🎨 **CRUD Generator**

### Basic Usage

```bash
php artisan make:crud {Name} [options]
```

### Options

| Option | Description |
|--------|-------------|
| `--all` | Generate all files (migration, factory, test) |
| `--sso` | Enable SSO Policy integration |
| `--module=` | SSO module name |
| `--soft-deletes` | Enable soft deletes |
| `--fulltext` | Enable full-text search |
| `--search-fields=` | Searchable columns |

### Examples

#### 1. Basic CRUD

```bash
php artisan make:crud Product --all
```

#### 2. CRUD with SSO

```bash
php artisan make:crud Invoice --sso --module=billing --all
```

**Permissions Required:**
- `app_name.billing.read`
- `app_name.billing.create`
- `app_name.billing.edit`
- `app_name.billing.delete`

#### 3. CRUD with Full-Text Search

```bash
php artisan make:crud Product \
  --fulltext \
  --search-fields=name,description,sku \
  --all
```

#### 4. CRUD with Soft Deletes

```bash
php artisan make:crud Order --soft-deletes --all
```

**Generated Methods:**
- `destroy()` - Soft delete
- `restore()` - Restore deleted record
- `forceDelete()` - Permanent delete

#### 5. Full Stack (All Features)

```bash
php artisan make:crud Product \
  --sso \
  --module=inventory \
  --soft-deletes \
  --fulltext \
  --search-fields=name,description,sku \
  --all
```

---

## 🔐 **SSO Integration**

### Middleware Usage

```php
// routes/api.php
Route::middleware(['sso.auth'])->group(function () {
    // Protected routes
});

// Super Admin only
Route::middleware(['sso.role:super-admin'])->group(function () {
    // Admin routes
});
```

### Controller Usage

```php
use App\Traits\HasSSOPolicy;

class ProductController extends BaseController
{
    use HasSSOPolicy;

    protected string $module = 'product';

    public function __construct(private ProductService $service)
    {
        $this->initializeSSOPolicy();
    }

    public function index(Request $request)
    {
        $this->authorizeRead($this->module);
        // Your code here...
    }
}
```

### Available Methods

```php
// Authorization (throws 403 if denied)
$this->authorizeRead('product');
$this->authorizeCreate('product');
$this->authorizeEdit('product');
$this->authorizeDelete('product');

// Check (returns boolean)
$canRead = $this->can('read', 'product');

// Get User Info
$userId = $this->getSSOUserId();
$userName = $this->getSSOUserName();
```

---

## 📁 **Project Structure**

```
. 
├── app/
│   ├── Console/Commands/          # CRUD Generators
│   ├── Http/
│   │   ├── Controllers/
│   │   │   ├── BaseController.php
│   │   │   └── SSO/              # SSO Controllers
│   │   ├── Middleware/            # SSO Middleware
│   │   └── Resources/
│   │       └── BaseResource.php
│   ├── Policies/SSOPolicy.php
│   ├── Repositories/
│   │   └── BaseRepository.php
│   └── Traits/HasSSOPolicy.php
├── database/migrations/
├── routes/api.php
├── CLAUDE.md                      # Complete Documentation
└── README.md                      # This file
```

---

## 📖 **Documentation**

See [`CLAUDE.md`](./CLAUDE.md) for complete documentation including:

- ✅ **CRUD Generator Reference**
- ✅ **SSO Integration Guide**
- ✅ **Repository Pattern Best Practices**
- ✅ **Full-Text Search Setup (PostgreSQL)**
- ✅ **Soft Deletes Guide**
- ✅ **API Documentation**
- ✅ **Testing Guide**
- ✅ **Troubleshooting**

---

## 🎯 **Best Practices**

### 1. Repository Pattern

✅ **DO:**
- Keep repositories focused on data access
- Use interfaces for flexibility

❌ **DON'T:**
- Put business logic in repositories
- Return Eloquent models directly (use Resources)

### 2. Service Layer

✅ **DO:**
- Handle business logic in services
- Use transactions for multi-step operations

❌ **DON'T:**
- Access database directly from controllers

### 3. SSO Integration

✅ **DO:**
- Always check permissions in controllers
- Use meaningful module names

❌ **DON'T:**
- Skip authorization checks
- Hardcode permissions

### 4. Full-Text Search

✅ **DO:**
- Add Full-Text index for text-heavy columns
- Use auto-detection (>= 3 chars = full-text, < 3 = LIKE)

❌ **DON'T:**
- Use LIKE for large datasets
- Forget to add GIN index

---

## 🧪 **Testing**

```bash
# All tests
php artisan test

# Specific test
php artisan test --filter ProductTest

# With coverage
php artisan test --coverage
```

---

## 🤝 **Contributing**

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

## 📝 **License**

This project is licensed under the MIT License.

---

## 🚀 **What's Next?**

1. **Generate Your First CRUD**
   ```bash
   php artisan make:crud Product --all --sso --fulltext
   ```

2. **Add Routes**
   ```php
   // routes/api.php
   Route::apiResource('products', ProductController::class);
   ```

3. **Run Migration**
   ```bash
   php artisan migrate
   ```

4. **Test Your API**
   ```bash
   curl -H "Authorization: Bearer YOUR_TOKEN" \
     http://localhost:8000/api/v1/products
   ```

---

**Happy Coding! 🎉**
