# Ecommerce Shopping Copilot

Full-stack AI-powered ecommerce storefront built with **FastAPI**, **MongoDB**, and **React + Tailwind CSS**.

## Implemented Features

- **Catalog & Search**: Product listing, category/brand/price/sort filters, pagination, product details, specs, and hybrid NLP + vector semantic search (`POST /api/v1/search/semantic`).
- **Authentication & Users**: JWT access/refresh authentication, PBKDF2 password hashing, profile management, and wishlist (`POST/DELETE /api/v1/wishlist/{id}`).
- **Cart, Checkout & Orders**: Persistent MongoDB cart with stock checks, simulated payment intents, GST & shipping calculation, and order history.
- **Reviews & Sentiment**: Star ratings, distribution summary, and automated review sentiment analysis.
- **AI Shopping Copilot**: Intent & entity extraction, RAG over product & store policy knowledge chunks, product recommendations, confirmable cart/compare actions, and feedback tracking.
- **Admin Console**: Dashboard metrics, product CRUD, and order status management.

## Run (Windows PowerShell)

Terminal 1 (Backend):

    cd backend
    py -m venv .venv
    Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    Copy-Item .env.example .env
    docker run -d --name shop-mongo -p 27017:27017 mongodb/mongodb-atlas-local
    python -m app.database.seed
    uvicorn app.main:app --reload

Terminal 2 (Frontend):

    cd frontend
    npm install
    Copy-Item .env.example .env
    npm run dev

Open http://localhost:5173 (API docs: http://localhost:8000/docs).

## Seeded Demo Accounts

- **Customer**: `shopper@shoppingcopilot.local` / `Shopper@123`
- **Admin**: `admin@shoppingcopilot.local` / `Admin@123`

## Tests

    cd backend
    pytest
