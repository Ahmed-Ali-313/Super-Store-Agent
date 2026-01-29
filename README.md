# 🛒 SuperStore AI Agent

An intelligent conversational AI assistant for retail store operations, powered by **OpenAI Agents SDK** with support for both **OpenAI** and **Google Gemini** APIs.

---

## 📋 Project Idea

SuperStore AI Agent is a conversational AI system designed to revolutionize how customers and store administrators interact with retail inventory. Instead of browsing through traditional interfaces, users can simply **chat** with an intelligent agent that understands natural language and provides instant, helpful responses.

The system features two specialized agents:
- **Customer Agent**: Helps shoppers find products, check availability, compare prices, and locate items in the store
- **Admin Agent**: Assists store managers with inventory management, stock updates, pricing changes, and product catalog management

---

## 🎯 Problem Solved

| Traditional Approach | SuperStore AI Solution |
|---------------------|----------------------|
| Customers struggle to find products in large stores | Natural language search: *"Where can I find organic milk?"* |
| Manual inventory checks are time-consuming | Instant stock queries: *"What products are running low?"* |
| Price comparisons require multiple searches | Smart filtering: *"Show me skincare products under $50"* |
| Staff training for inventory systems is expensive | Intuitive chat interface anyone can use |
| No after-hours customer support | 24/7 AI-powered assistance |

---

## 🛠️ Tech Stack

### Backend
| Technology | Purpose |
|------------|---------|
| **Python 3.11+** | Core programming language |
| **OpenAI Agents SDK** | AI agent framework with function tools |
| **FastAPI** | High-performance REST API framework |
| **SQLAlchemy** | Database ORM |
| **MySQL** | Relational database |
| **PyMySQL** | MySQL database driver |
| **JWT (python-jose)** | Authentication tokens |
| **bcrypt** | Password hashing |
| **Uvicorn** | ASGI server |

### Frontend
| Technology | Purpose |
|------------|---------|
| **React 19** | UI framework |
| **Vite** | Build tool & dev server |
| **Tailwind CSS 4** | Styling |
| **React Router** | Client-side routing |
| **Lucide React** | Icons |

### AI/LLM
| Provider | Model |
|----------|-------|
| **Google Gemini** (Active) | gemini-2.5-flash |
| **OpenAI** (Alternative) | gpt-4o, gpt-4o-mini |

---

## ⚡ Project Functionalities

### Customer Features
- 🔍 **Product Search**: Search by name, brand, or description
- 📦 **Category Browsing**: Browse Grocery, Skincare, and Electronics
- 📍 **Product Location**: Get exact aisle, shelf, and section
- 💰 **Price Filtering**: Find products under a price or within a range
- ✅ **Stock Check**: Real-time availability status
- 🎤 **Voice Input**: Speak your queries (frontend)

### Admin Features
- 📊 **Inventory Overview**: View all products with stock levels
- ⚠️ **Low Stock Alerts**: Find products needing restocking
- ✏️ **Stock Management**: Update inventory quantities
- 💵 **Price Management**: Modify product pricing
- ➕ **Add Products**: Create new product entries
- 🗑️ **Delete Products**: Remove products from catalog

### System Features
- 🔐 **JWT Authentication**: Secure role-based access
- 💬 **Conversation History**: Maintains chat context
- 🔄 **Real-time Updates**: Instant database synchronization
- 📱 **Responsive Design**: Works on desktop and mobile

---

## 🗄️ Database Connection

### Prerequisites
1. Install **MySQL Server** (version 8.0+ recommended)
2. Create a database named `superstore_db`

### Database Setup

```sql
-- Create the database
CREATE DATABASE superstore_db;

-- Create a user (optional, or use root)
CREATE USER 'superstore_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON superstore_db.* TO 'superstore_user'@'localhost';
FLUSH PRIVILEGES;
```

### Database Schema

The application uses three main tables:

**Products Table**
```sql
CREATE TABLE products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,  -- Grocery, Skincare, Electronics
    price FLOAT NOT NULL,
    stock_quantity INT NOT NULL DEFAULT 0,
    location_aisle VARCHAR(10) NOT NULL,
    location_shelf VARCHAR(10) NOT NULL,
    location_section VARCHAR(10) NOT NULL,
    description TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_brand (brand),
    INDEX idx_name (name)
);
```

**Users Table**
```sql
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL,  -- 'customer' or 'admin'
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_name (name),
    INDEX idx_email (email)
);
```

**User Sessions Table**
```sql
CREATE TABLE user_sessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    user_email VARCHAR(255) NOT NULL,
    user_role VARCHAR(20) NOT NULL,
    conversation_history JSON,
    actions_performed JSON,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id)
);
```

> **Note**: Tables are automatically created when you run `seed_data.py`

---

## 🔑 API Configuration

### Option 1: Google Gemini (Default - Active)

1. Get your API key from [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Add to your `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

### Option 2: OpenAI

1. Get your API key from [OpenAI Platform](https://platform.openai.com/api-keys)
2. Add to your `.env` file:

```env
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

3. Update the configuration files:
   - In `src/config.py`: Comment out Gemini config, uncomment OpenAI config
   - In `src/agents/customer.py` and `src/agents/admin.py`: Switch to OpenAI model initialization

### Complete `.env` File Example

```env
# ===========================================
# API Configuration (Choose one)
# ===========================================
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash

# OPENAI_API_KEY=your_openai_api_key
# OPENAI_MODEL=gpt-4o-mini

# ===========================================
# Database Configuration
# ===========================================
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=superstore_db

# ===========================================
# JWT Configuration
# ===========================================
JWT_SECRET_KEY=your-super-secret-key-change-this-in-production
```

---

## 🚀 Project Setup (Step by Step)

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd superstore_agent
```

### Step 2: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Backend Dependencies

```bash
pip install -e .
```

Or install directly:
```bash
pip install openai-agents sqlalchemy pymysql python-dotenv cryptography fastapi uvicorn python-multipart python-jose[cryptography] pydantic[email] email-validator bcrypt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the root directory:

```env
GEMINI_API_KEY=your_api_key_here
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=superstore_db
JWT_SECRET_KEY=your-secret-key
```

### Step 5: Set Up Database

```bash
# Create tables and seed sample data
python -m src.seed_data
```

This will:
- Create all required database tables
- Add sample products (Grocery, Skincare, Electronics)
- Create default admin and customer accounts

### Step 6: Start Backend Server

```bash
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc

### Step 7: Set Up Frontend

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

The frontend will be available at: http://localhost:5173

---

## 📁 Project Structure

```
superstore_agent/
├── src/
│   ├── __init__.py
│   ├── config.py           # Configuration (API keys, DB settings)
│   ├── database.py         # Database connection
│   ├── models.py           # SQLAlchemy models
│   ├── tools.py            # AI function tools (@function_tool)
│   ├── auth.py             # Authentication utilities
│   ├── seed_data.py        # Database seeding script
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── customer.py     # Customer agent (product search, info)
│   │   └── admin.py        # Admin agent (inventory management)
│   └── api/
│       ├── __init__.py
│       ├── main.py         # FastAPI application
│       ├── schemas.py      # Pydantic schemas
│       └── routes/
│           ├── __init__.py
│           ├── auth.py     # Login/Register endpoints
│           ├── chat.py     # Customer chat endpoint
│           └── admin.py    # Admin chat endpoint
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Main application
│   │   ├── api.js          # API client
│   │   ├── components/     # Reusable components
│   │   ├── context/        # React contexts
│   │   └── routes/         # Page components
│   ├── package.json
│   └── vite.config.js
├── .env                    # Environment variables
├── pyproject.toml          # Python project configuration
└── README.md
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/api/auth/register` | Register new user | No |
| POST | `/api/auth/login` | User login | No |
| POST | `/api/chat` | Customer chat | JWT |
| POST | `/api/admin/chat` | Admin chat | JWT (admin) |

---

## 💬 Example Conversations

### Customer Agent
```
User: "I'm looking for milk"
Agent: "I found several milk products for you..."

User: "Which skincare products are under $30?"
Agent: "Here are skincare products priced under $30..."

User: "Where can I find Dove soap?"
Agent: "Dove Beauty Bar is located at Aisle 2, Shelf B, Section 3..."
```

### Admin Agent
```
User: "Show me products with low stock"
Agent: "Here are products with stock below 5 units..."

User: "Update the price of product ID 15 to $24.99"
Agent: "Successfully updated the price to $24.99..."

User: "Add a new grocery product"
Agent: "Please provide the product details: name, brand, price..."
```

---

## 📄 License

This project is for educational and demonstration purposes.

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
