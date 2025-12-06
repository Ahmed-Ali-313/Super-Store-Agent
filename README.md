# Superstore Agent System

## What is This Project?

The **Superstore Agent System** is an intelligent conversational AI application that helps manage and interact with a superstore's inventory and customer support. It uses Google Gemini 2.5 Flash AI to understand natural language queries and provides real-time responses through a command-line interface.

The system consists of two specialized agents:
- **Customer Agent**: Helps customers find products, check availability, and get pricing information
- **Admin Agent**: Allows store administrators to manage inventory (add, update, delete products)

## Problem It Solves

### For Customers
- **Time-Consuming Product Search**: Instead of manually browsing aisles or asking staff, customers can simply ask "Where is organic milk?" and get instant locations and pricing
- **Stock Availability**: Customers want to know if a product is in stock before going to the store
- **Product Information**: Quick access to prices, locations (aisle/shelf), and product details

### For Store Administrators
- **Manual Inventory Management**: Admin staff can now use natural language to manage products instead of complex database commands
- **Inventory Updates**: Quickly add new products, update prices, manage stock levels through conversation
- **Time Efficiency**: Reduces training time for inventory management systems

## Key Features

### Customer Agent [CUSTOMER]
- [AUTH] Email-based registration and login
- [SEARCH] Natural language product search ("I'm looking for organic milk")
- [CATEGORY] Browse products by category (Grocery, Electronics, Skincare)
- [AVAILABILITY] Real-time stock checking
- [DETAILS] Get product prices, locations, and descriptions
- [HISTORY] Automatic conversation history restoration per session
- [AI] Powered by Google Gemini 2.5 Flash for intelligent responses

### Admin Agent [ADMIN]
- [AUTH] Admin-only login with security
- [ADD] Add new products with details (name, price, stock, location)
- [UPDATE] Update product information and prices
- [DELETE] Remove products from inventory
- [INVENTORY] Full inventory control and management
- [AI] Powered by Google Gemini 2.5 Flash for natural language commands

### Backend Features
- [DATABASE] MySQL integration for data persistence
- [AUTHENTICATION] Secure email-based authentication with password hashing
- [SESSIONS] User session management with conversation history
- [API] Optional FastAPI REST endpoints for future web integration
- [MODELS] Comprehensive SQLAlchemy ORM models

## Technology Stack

- **AI/LLM**: Google Gemini 2.5 Flash API
- **Language**: Python 3.11+
- **Database**: MySQL 8.0+
- **ORM**: SQLAlchemy
- **Authentication**: Python-Jose (JWT), Passlib
- **API**: FastAPI (optional backend)
- **Package Manager**: UV

---

# Installation & Setup

## Prerequisites

Ensure you have the following installed:
- Python 3.11 or higher
- MySQL 8.0 or higher
- UV package manager (or pip)

## Step 1: Navigate to Project Directory

```bash
cd e:\lastfolder2\superstore_agent
```

## Step 2: Install Dependencies

Using UV (recommended):
```bash
uv sync
```

Or using pip:
```bash
pip install -r requirements.txt
```

## Step 3: Create Environment Configuration File

Create a `.env` file in the project root directory:

```env
# Google Gemini API Key (get from https://aistudio.google.com/)
GEMINI_API_KEY=your-actual-gemini-api-key-here

# MySQL Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=your-mysql-password
MYSQL_DATABASE=superstore_db
```

**How to get a Gemini API Key:**
1. Visit [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Click "Get API Key"
4. Copy the key and paste it in your `.env` file

## Step 4: Set Up MySQL Database

Open terminal and start MySQL:

```bash
mysql -u root -p
```

Enter your MySQL password, then create the database:

```sql
CREATE DATABASE superstore_db;
EXIT;
```

## Step 5: Initialize Database

Run the seed script to create tables and populate sample products:

```bash
python src/seed_data.py
```

Expected output:
```
Initializing database...
[OK] Database tables created successfully!

Seeding database with 50 products...
[OK] Successfully seeded 50 products!

==================================================
SEEDING SUMMARY
==================================================
Grocery items: 20
Electronics items: 15
Skincare items: 15
Total products: 50
==================================================
```

---

# Running the Project

## Start the Agent System

```bash
python run_agent.py
```

You will see this menu:

```
============================================================
[STORE] Superstore Agent System
============================================================

Which agent would you like to run?

1. [CUSTOMER] Customer Agent - Browse and search products
2. [ADMIN] Admin Agent - Manage inventory (update/add/delete)
3. [EXIT] Exit
============================================================

Enter your choice (1/2/3):
```

## Using the Customer Agent

Choose option **1**:

```
[CUSTOMER] Launching Customer Agent...

[CUSTOMER] Welcome to Our Superstore Customer Agent [AI]
============================================================

[AUTH] Authentication
1. Login
2. Register as new customer

Choose (1 or 2): 2
[EMAIL] Enter your email: john@example.com
[PASSWORD] Enter your password: password123

[AUTH] Chat with Agent
Ask me anything about products, inventory, or pricing!
Type 'exit' to quit

You: Where can I find organic milk?

Agent: I found organic milk in Aisle 5, Shelf 2. 
       We have 24 units in stock at $4.99 per unit.

You: Show me skincare products

Agent: Here are our skincare products:
       1. Moisturizer - $12.99 (Aisle 3, Shelf 2)
       2. Face Wash - $8.99 (Aisle 3, Shelf 1)
       3. Body Lotion - $10.99 (Aisle 3, Shelf 3)

You: exit
```

## Using the Admin Agent

Choose option **2**:

```
[ADMIN] Launching Admin Agent...

[ADMIN] Welcome to Superstore Admin Agent
============================================================

[AUTH] Authentication
1. Login as admin
2. Register as admin (first-time setup)

Choose (1 or 2): 1
[EMAIL] Enter admin email: admin@store.com
[PASSWORD] Enter admin password: admin123

[OK] Authentication successful!

[ADMIN] Chat with Agent
Ask me to add, update, or delete products!
Type 'exit' to quit

You: Add new product - Almond Milk, $5.99, 100 units, Aisle 5 Shelf 3

Agent: [OK] Product added successfully!
       Name: Almond Milk
       Price: $5.99
       Stock: 100 units
       Location: Aisle 5, Shelf 3

You: Update Whole Wheat Bread price to $4.49

Agent: [OK] Product updated!
       Name: Whole Wheat Bread
       New Price: $4.49

You: Delete expired milk

Agent: [OK] Product deleted!
       Name: Expired Milk

You: exit
```

---

# Project Structure

```
superstore_agent/
├── run_agent.py                  # Main entry point - agent selector menu
├── pyproject.toml                # Project dependencies and metadata
├── .env                          # Configuration (create this file)
├── .env.example                  # Configuration template
├── README.md                     # This file
│
└── src/
    ├── __init__.py
    ├── agent_customer.py         # Customer agent chat logic
    ├── agent_admin.py            # Admin agent chat logic
    ├── auth.py                   # User authentication and registration
    ├── database.py               # Database connection and setup
    ├── models.py                 # SQLAlchemy ORM models
    ├── tools_customer.py         # Customer search and product tools
    ├── tools_admin.py            # Admin inventory management tools
    ├── seed_data.py              # Database seeding script
    ├── reset_accounts.py         # Account and session management
    ├── config.py                 # Configuration constants
    └── api/                      # Optional FastAPI backend
        ├── __init__.py
        ├── main.py               # FastAPI application
        ├── schemas.py            # Pydantic models
        └── routes/
            ├── __init__.py
            ├── auth.py           # Authentication endpoints
            ├── chat.py           # Chat endpoints
            └── admin.py          # Admin endpoints
```

---

# Database Schema

## Users Table
Stores user account information:
- `user_id` - Primary Key (Auto-increment)
- `email` - Unique email address
- `password_hash` - Securely hashed password
- `role` - Either 'customer' or 'admin'
- `created_at` - Account creation timestamp

## UserSession Table
Stores user sessions and conversation history:
- `session_id` - Primary Key
- `user_id` - Foreign Key (links to Users table)
- `email` - User's email address
- `role` - User's role ('customer' or 'admin')
- `conversation_history` - JSON array storing all messages
- `created_at` - Session start time
- `updated_at` - Last activity time

## Products Table
Stores product inventory:
- `product_id` - Primary Key (Auto-increment)
- `name` - Product name
- `category` - Product category (Grocery, Electronics, Skincare)
- `price` - Product price in dollars
- `stock` - Available quantity
- `aisle` - Aisle location (e.g., "A5")
- `shelf` - Shelf location (e.g., "S3")
- `section` - Section information (e.g., "SEC-A")
- `description` - Product description
- `created_at` - Record creation time

---

# Account Management

## Reset All User Accounts

To clear all user accounts and sessions:

```bash
python -c "from src.reset_accounts import main; main()"
```

You'll see an admin authentication menu where you can:
- Delete all accounts and sessions
- Delete only customer accounts
- Delete only admin accounts
- View account statistics
- Exit

---

# Troubleshooting

## Database Connection Error

**Error:** `Connection refused` or `Unknown database 'superstore_db'`

**Solution:**
```bash
# Verify MySQL is running
mysql -u root -p

# Create database if needed
mysql -u root -p -e "CREATE DATABASE superstore_db;"

# Check your .env file has correct credentials
cat .env
```

## API Key Not Working

**Error:** `Invalid API key` or `API rate limit exceeded`

**Solution:**
```bash
# 1. Get a new Gemini API key from https://aistudio.google.com/
# 2. Update your .env file with the new key
# 3. Save and restart the agent
```

## Module Import Errors

**Error:** `ModuleNotFoundError: No module named 'src'`

**Solution:**
```bash
# 1. Make sure you're in the project root directory
cd e:\lastfolder2\superstore_agent

# 2. Reinstall dependencies
uv sync

# 3. Verify src/__init__.py exists
ls src/__init__.py
```

## Terminal Display Issues

**Issue:** Strange characters or encoding errors in Windows terminal

**Solution:** All emoji characters have been replaced with text labels like `[OK]`, `[ERROR]`, `[WARNING]`. This ensures maximum compatibility with Windows CMD and PowerShell terminals.

## Database Initialization Failed

**Error:** `Table already exists` when running seed_data.py

**Solution:**
```bash
# Reset your database
mysql -u root -p superstore_db -e "DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS user_sessions; DROP TABLE IF EXISTS users;"

# Then run seed_data.py again
python src/seed_data.py
```

---

# Command Reference

| Command | Purpose |
|---------|---------|
| `python run_agent.py` | Start the agent selector menu |
| `uv sync` | Install all project dependencies |
| `python src/seed_data.py` | Initialize and seed the database |
| `python -c "from src.reset_accounts import main; main()"` | Manage user accounts |
| `python src/api/main.py` | Start the optional FastAPI backend server |

---

# Example Use Cases

### Customer Use Case 1: Find a Product
```
You: Where can I find coffee?

Agent: I found coffee in Aisle 2, Shelf 1. 
       We have 50 units in stock at $9.99 per unit.
```

### Customer Use Case 2: Check Stock
```
You: Is iPhone 15 available?

Agent: Yes! We have 5 units of iPhone 15 in stock 
       at $999.99. Located at Aisle 8, Shelf 2.
```

### Admin Use Case 1: Add a Product
```
You: Add new product - Greek Yogurt, $6.99, 80 units, Aisle 4 Shelf 2

Agent: [OK] Product added successfully!
       Name: Greek Yogurt
       Price: $6.99
       Stock: 80 units
       Location: Aisle 4, Shelf 2
```

### Admin Use Case 2: Update Product Price
```
You: Update coffee price to $8.99

Agent: [OK] Product updated!
       Name: Coffee
       New Price: $8.99
```

### Admin Use Case 3: Delete Product
```
You: Delete the expired milk

Agent: [OK] Product deleted!
       Name: Expired Milk
```

---

# Features Summary

✓ **Natural Language AI** - Gemini 2.5 Flash understands customer requests  
✓ **Secure Authentication** - Email-based login with encrypted passwords  
✓ **Session Management** - Conversation history saved per user per session  
✓ **Real-Time Inventory** - Live stock and pricing information  
✓ **Admin Controls** - Full inventory management capabilities  
✓ **MySQL Database** - Persistent data storage  
✓ **Windows Compatible** - Works on Windows, Mac, and Linux  
✓ **Easy Setup** - Just 5 steps to get running  
✓ **CLI Interface** - No complex UI, simple terminal-based interaction  
✓ **Open Source** - All code included and modifiable  

---

# Dependencies

**Core Dependencies:**
- `google-generativeai` - Gemini AI API integration
- `sqlalchemy` - Database ORM library
- `pymysql` - MySQL database connector
- `python-dotenv` - Environment variable loading
- `python-jose` - JWT authentication
- `passlib` - Password hashing
- `email-validator` - Email validation

**Optional Dependencies (for backend API):**
- `fastapi` - Modern web framework
- `uvicorn` - ASGI application server

---

# Getting Help

If you encounter issues:

1. **Check the Troubleshooting section** above for common problems
2. **Verify your .env file** has all required values
3. **Ensure MySQL is running** and database exists
4. **Reinstall dependencies** with `uv sync`
5. **Check the code comments** in `src/` files for detailed explanations

---

# What Comes Next?

After you have the basic system running, you can:
- Customize product categories and data
- Add more search capabilities
- Integrate with real POS systems
- Create a web dashboard
- Add mobile app support
- Implement advanced analytics

---

**Ready to get started?**

Run this command to launch the agent system:
```bash
python run_agent.py
```

Then choose either Customer Agent (1) or Admin Agent (2) and start chatting!
