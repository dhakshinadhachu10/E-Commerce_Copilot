
# E-Commerce Shopping Copilot

Full-stack AI-powered ecommerce storefront built with **FastAPI, MongoDB, React, and Tailwind CSS**.

## 🚀 Features

- **Product Catalog & Search:** Product listing, category, brand, price filters, sorting, pagination, and product details.
- **Authentication:** JWT access and refresh authentication, password hashing, and profile management.
- **Shopping Cart:** Persistent MongoDB cart with stock validation.
- **Checkout & Orders:** Payment intent simulation, GST and shipping calculation, and order history.
- **Reviews & Sentiment:** Product ratings, review distribution, and sentiment analysis.
- **AI Shopping Copilot:** NLP intent detection, entity extraction, RAG, semantic search, and product recommendations.
- **Admin Dashboard:** Dashboard metrics, product management, and order status management.
- **Wishlist:** Add and remove products from wishlist.

## 🛠️ Tech Stack

### Frontend
- React.js
- JavaScript
- Tailwind CSS
- Vite

### Backend
- Python
- FastAPI
- Pydantic
- JWT Authentication

### Database
- MongoDB
- PyMongo

### AI & NLP
- NLP
- Vector Search
- RAG
- Semantic Search

## 📁 Project Structure

```text
shopping-copilot/
│
├── backend/
│   ├── app/
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   ├── public/
│   ├── package.json
│   └── .env.example
│
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone Repository

```bash
git clone https://github.com/dhakshinadhachu10/E-Commerce_Copilot.git
cd E-Commerce_Copilot
```

### 2. Backend Setup

```bash
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Configure your MongoDB connection and other environment variables in `.env`.

Start the backend:

```bash
uvicorn app.main:app --reload
```

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

## 🌐 Application URLs

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 🧪 Run Tests

```bash
cd backend
pytest
```

## 👨‍💻 Developer

Developed as an AI-powered E-Commerce Shopping Copilot project.

**Technologies:** React | FastAPI | MongoDB | Python | NLP | RAG
```
