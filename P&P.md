# P&P: Plan & Proceed

> Rules, conventions, and architecture decisions for the Macro Calory Tracker backend.

---

## 1. Project Overview

| Item          | Value                                    |
|---------------|------------------------------------------|
| Framework     | Django 6.0 + Django REST Framework 3.17  |
| Language      | Python 3.13                              |
| Package Mgr   | uv                                       |
| Database      | PostgreSQL (via `dj-database-url`)       |
| Auth          | Clerk (JWT verification via PyJWT + JWKS)|
| AI            | Google Gemini API (food scan + voice)    |
| Timezone      | Asia/Kolkata                             |
| API Prefix    | `/api/v1/`                               |

---

## 2. Architecture Rules

### 2.1 App Structure
Every Django app follows this layout:
```
app_name/
├── __init__.py
├── apps.py
├── models.py       # Django ORM models
├── serializers.py   # DRF serializers
├── views.py         # DRF views / viewsets
├── urls.py          # URL patterns for this app
├── admin.py         # Django admin registration
├── utils.py         # Business logic (optional)
├── signals.py       # Django signals (optional)
└── migrations/      # Auto-generated
```

### 2.2 Apps & Responsibilities

| App          | Models                        | Responsibility                          |
|--------------|-------------------------------|-----------------------------------------|
| `core`       | (none)                        | Auth backend, permissions, pagination, mixins |
| `accounts`   | User, UserProfile             | User management, onboarding, BMR/TDEE   |
| `foods`      | FoodItem                      | Food database, barcode lookup, recent    |
| `recipes`    | Recipe, RecipeIngredient      | User recipe CRUD with ingredients        |
| `combos`     | Combo, ComboItem              | Meal combo CRUD                          |
| `meals`      | MealLog, MealLogEntry         | Daily meal logging, daily summary        |
| `water`      | WaterLog                      | Water intake tracking                    |
| `meal_plans` | MealPlan                      | Weekly meal planning                     |
| `progress`   | DailySummary, Streak          | Analytics, streaks, trends, insights     |
| `scanning`   | FoodScanLog                   | AI food detection, barcode, voice parse  |
| `export`     | (none)                        | CSV/JSON data export                     |

### 2.3 Model Conventions
- All models use **UUID** primary keys.
- All models include `created_at` (auto_now_add) and `updated_at` (auto_now) where applicable.
- Nutrition fields use `DecimalField(max_digits=7, decimal_places=1)`.
- Foreign keys to User use `settings.AUTH_USER_MODEL`.
- Computed fields (BMR, TDEE, calorie target, macro percentages) are calculated in `model.save()`.
- Denormalized fields (name on MealLogEntry, RecipeIngredient, etc.) are used for display stability when the source record is deleted.

### 2.4 Serializer Conventions
- **Read serializer**: full fields, nested related objects.
- **List serializer**: compact fields for collection endpoints.
- **Create/Update serializer**: accepts input, handles nested writes.
- Computed fields are always `read_only`.
- Totals (recipe calories, combo calories) are auto-computed from children during create/update.

### 2.5 View Conventions
- Use `ModelViewSet` for standard CRUD.
- Use `APIView` for custom actions (daily summary, water increment, scan).
- `UserFilterMixin` auto-filters queryset by `request.user`.
- `AutoUserMixin` auto-sets `user = request.user` on create.
- All endpoints require authentication by default (`IsAuthenticated`).

---

## 3. Authentication Flow

```
┌──────────────┐     ┌──────────┐     ┌──────────────┐
│ React Native │────>│  Clerk   │────>│ Clerk Cloud  │
│   (Frontend) │<────│   SDK    │<────│ (Auth Server)│
└──────┬───────┘     └──────────┘     └──────────────┘
       │ Bearer JWT
       ▼
┌──────────────┐     ┌──────────────────────────────────┐
│ Django DRF   │────>│ ClerkJWTAuthentication            │
│  (Backend)   │     │  1. Fetch JWKS from Clerk         │
│              │     │  2. Verify JWT signature (RS256)   │
│              │     │  3. Validate issuer & expiry       │
│              │     │  4. Extract clerk_id from 'sub'    │
│              │     │  5. get_or_create Django User      │
└──────────────┘     └──────────────────────────────────┘
```

**Key points:**
- No login/register endpoints on Django — Clerk handles all auth UI.
- Backend only verifies tokens and maps to Django User.
- User is auto-created on first authenticated request.
- `CLERK_JWKS_URL` and `CLERK_ISSUER` must be set in `.env`.

---

## 4. API Route Map

```
api/v1/
├── auth/account/delete/               DELETE  - Delete account
├── users/me/                          GET|PATCH - User info & settings
├── users/me/profile/                  GET|PUT   - Onboarding profile
├── users/me/onboarding/complete/      POST      - Mark onboarded
├── foods/                             GET|POST  - Food CRUD
├── foods/{id}/                        GET|PATCH|DELETE
├── foods/barcode/{code}/              GET       - Barcode lookup
├── foods/recent/                      GET       - Recent foods
├── recipes/                           GET|POST  - Recipe CRUD
├── recipes/{id}/                      GET|PUT|DELETE
├── combos/                            GET|POST  - Combo CRUD
├── combos/{id}/                       GET|PUT|DELETE
├── meals/                             GET|POST  - Meal log CRUD
├── meals/{id}/                        GET|PATCH|DELETE
├── meals/{id}/entries/                POST      - Add entry
├── meals/entries/{id}/                PATCH|DELETE - Edit/delete entry
├── meals/daily-summary/               GET       - Daily nutrition
├── water/                             GET|PUT   - Water log
├── water/increment/                   PATCH     - +1 glass
├── meal-plans/                        GET|POST  - Meal plan CRUD
├── meal-plans/{id}/                   GET|PUT|DELETE
├── meal-plans/{id}/log/               POST      - Plan → meal log
├── progress/streak/                   GET       - Streak data
├── progress/trends/                   GET       - Calorie/macro trends
├── progress/summary/                  GET       - Period summary stats
├── progress/insights/                 GET       - AI insight cards
├── scan/image/                        POST      - Food image detection
├── scan/barcode/                      POST      - Barcode lookup
├── scan/voice/                        POST      - Voice transcription
└── export/                            GET       - CSV/JSON export
```

---

## 5. Environment Setup Steps

### 5.1 First-time Setup
```bash
# 1. Clone and enter the project
cd macro-server

# 2. Install dependencies
uv sync

# 3. Copy and configure environment
cp .env.example .env
# Edit .env with your PostgreSQL URI, Clerk keys, Gemini key

# 4. Create database tables
uv run python manage.py migrate

# 5. Create superuser (optional, for admin panel)
uv run python manage.py createsuperuser

# 6. Run development server
uv run python manage.py runserver
```

### 5.2 Adding Dependencies
```bash
uv add <package-name>
```

### 5.3 Creating Migrations After Model Changes
```bash
uv run python manage.py makemigrations <app_name>
uv run python manage.py migrate
```

---

## 6. Coding Rules

### 6.1 General
- All business logic goes in `utils.py`, not in views or serializers.
- Views handle HTTP concerns only (request parsing, response formatting).
- Serializers handle validation and data transformation.
- No raw SQL — use Django ORM.
- No print statements — use `logging` module if needed.

### 6.2 Naming
- Models: PascalCase singular (`MealLog`, not `MealLogs`).
- DB tables: snake_case plural, set explicitly via `Meta.db_table`.
- URL paths: kebab-case (`meal-plans/`, not `meal_plans/`).
- Serializer fields: snake_case matching model fields.
- View classes: PascalCase ending in `View` or `ViewSet`.

### 6.3 Error Handling
- Use DRF's built-in exception handling (`raise_exception=True` on serializers).
- Return appropriate HTTP status codes (201 for create, 204 for delete, 404 for not found).
- Never expose internal errors to the client.

### 6.4 Security
- Never commit `.env` files.
- All endpoints require `IsAuthenticated` by default.
- Object-level permissions via `IsOwner` / `IsOwnerOrReadOnly`.
- Users can only access their own data (enforced by `UserFilterMixin`).
- Food items: system foods are read-only to all, user foods editable by creator only.

### 6.5 Testing (Future)
- Unit tests in `app_name/tests/`.
- Test each serializer, view, and utility function independently.
- Use `APITestCase` from DRF.
- Mock external APIs (Gemini, Open Food Facts) in tests.

---

## 7. Data Flow

### 7.1 Meal Logging → Daily Summary → Streak
```
User logs meal
    → MealLogEntry created
        → post_save signal fires
            → update_daily_summary() recalculates DailySummary for that date
                → update_streak() checks consecutive logging days
```

### 7.2 Onboarding → Profile → Calorie Target
```
User submits profile (PUT /users/me/profile/)
    → UserProfile.save() triggers:
        → calculate_bmr() (Mifflin-St Jeor)
        → calculate_tdee() (BMR × activity multiplier)
        → calculate_calorie_target() (TDEE ± goal offset)
        → get_macro_split() (carb/protein/fat percentages)
    → Computed values stored on profile
```

### 7.3 Food Scanning
```
Image upload → Gemini Vision API → parsed nutrition JSON → returned to client
Barcode scan → local DB lookup → fallback to Open Food Facts API → auto-create FoodItem
Voice input  → Gemini text API → parsed food items with nutrition → returned to client
```

---

## 8. Key Business Logic Reference

### Calorie Calculations (matching frontend)
| Formula | Value |
|---------|-------|
| BMR (Male)   | `10 × weight_kg + 6.25 × height_cm - 5 × age + 5` |
| BMR (Female) | `10 × weight_kg + 6.25 × height_cm - 5 × age - 161` |
| BMR (Other)  | Average of male and female |
| TDEE | `BMR × activity_multiplier` |
| Activity multipliers | sedentary=1.2, light=1.375, moderate=1.55, very=1.725 |
| Goal offsets | lose=-300, gain=+300, maintain=0, track=0 |

### Macro Splits by Goal
| Goal     | Carbs | Protein | Fat |
|----------|-------|---------|-----|
| Lose     | 40%   | 30%     | 30% |
| Gain     | 40%   | 35%     | 25% |
| Maintain | 50%   | 25%     | 25% |
| Track    | 50%   | 25%     | 25% |

### Restaurant Adjustment
- When `is_restaurant=True`: calories × 1.25, fat × 1.25
- Accounts for extra oil/butter in restaurant cooking

### On-Target Threshold
- User is "on target" if daily calories are within ±10% of their calorie target

### Indian Portion Units
| Unit    | Grams |
|---------|-------|
| katori  | 150g  |
| roti    | 40g   |
| glass   | 250ml |
| spoon   | 15g   |
| bowl    | 200g  |
| plate   | 300g  |

---

## 9. Deployment Checklist

- [ ] Set `DEBUG=False` in production `.env`
- [ ] Set a strong `SECRET_KEY`
- [ ] Configure real `DATABASE_URL` (PostgreSQL)
- [ ] Set Clerk production keys (`CLERK_SECRET_KEY`, `CLERK_JWKS_URL`, `CLERK_ISSUER`)
- [ ] Set `GEMINI_API_KEY`
- [ ] Configure `ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`
- [ ] Run `uv run python manage.py migrate`
- [ ] Run `uv run python manage.py collectstatic`
- [ ] Serve with gunicorn: `uv run gunicorn config.wsgi:application`
- [ ] Set up media file storage (S3 or equivalent) for food scan images

---

## 10. Upcoming / TODO

- [ ] Clerk webhook endpoint for user sync (email changes, deletions)
- [ ] Seed data management command for system food items
- [ ] Rate limiting on scan endpoints
- [ ] Pagination on all list endpoints (already configured globally)
- [ ] Full test suite
- [ ] Social features (app currently shows "Coming soon")
- [ ] Push notifications for meal reminders
- [ ] Caching layer (Redis) for frequently accessed data
