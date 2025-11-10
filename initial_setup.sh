#!/bin/bash

# MyRemoteDesk - Initial Setup Script
# This script performs the initial setup for all components

echo "================================================"
echo "🔧 MyRemoteDesk - Initial Setup"
echo "================================================"
echo ""

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Color codes for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo -e "${BLUE}📋 Checking prerequisites...${NC}"
echo ""

# Check Python
if command_exists python3; then
    PYTHON_VERSION=$(python3 --version)
    echo -e "${GREEN}✓ Python: $PYTHON_VERSION${NC}"
else
    echo -e "${RED}✗ Python 3 is not installed${NC}"
    exit 1
fi

# Check Node.js
if command_exists node; then
    NODE_VERSION=$(node --version)
    echo -e "${GREEN}✓ Node.js: $NODE_VERSION${NC}"
else
    echo -e "${RED}✗ Node.js is not installed${NC}"
    exit 1
fi

# Check npm
if command_exists npm; then
    NPM_VERSION=$(npm --version)
    echo -e "${GREEN}✓ npm: $NPM_VERSION${NC}"
else
    echo -e "${RED}✗ npm is not installed${NC}"
    exit 1
fi

# Check PostgreSQL
if command_exists psql; then
    POSTGRES_VERSION=$(psql --version)
    echo -e "${GREEN}✓ PostgreSQL: $POSTGRES_VERSION${NC}"
else
    echo -e "${RED}✗ PostgreSQL is not installed${NC}"
    echo -e "${YELLOW}  Install with: brew install postgresql (macOS) or sudo apt install postgresql (Linux)${NC}"
    exit 1
fi

echo ""
echo "================================================"
echo -e "${BLUE}📊 Step 1: Setting up PostgreSQL Database${NC}"
echo "================================================"
echo ""

# Check if PostgreSQL is running
if pg_isready -q; then
    echo -e "${GREEN}✓ PostgreSQL is running${NC}"
else
    echo -e "${YELLOW}Starting PostgreSQL...${NC}"
    if [[ "$OSTYPE" == "darwin"* ]]; then
        brew services start postgresql
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo systemctl start postgresql
    fi
    sleep 3
fi

# Create database
echo ""
echo "Creating database 'remote_monitoring'..."
echo ""
echo -e "${YELLOW}You may be prompted for PostgreSQL password (default: 'stali')${NC}"
echo ""

# Try to create database (will fail gracefully if already exists)
psql -U postgres -c "CREATE DATABASE remote_monitoring;" 2>/dev/null && \
    echo -e "${GREEN}✓ Database created${NC}" || \
    echo -e "${YELLOW}⚠ Database might already exist${NC}"

echo ""
echo "================================================"
echo -e "${BLUE}🌐 Step 2: Setting up Django Web Application${NC}"
echo "================================================"
echo ""

cd "$SCRIPT_DIR/MyRemoteDeskWebApp"

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment already exists${NC}"
else
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip -q

# Install requirements
echo "Installing Python dependencies..."
echo -e "${YELLOW}This may take a few minutes...${NC}"
pip install -r requirements.txt -q

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Python dependencies installed${NC}"
else
    echo -e "${RED}✗ Error installing Python dependencies${NC}"
    echo -e "${YELLOW}Try manually: pip install -r requirements.txt${NC}"
fi

# Run migrations
echo ""
echo "Running database migrations..."
python manage.py makemigrations
python manage.py migrate

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Migrations completed${NC}"
else
    echo -e "${RED}✗ Error running migrations${NC}"
fi

# Create superuser
echo ""
echo "================================================"
echo -e "${YELLOW}Create Django Superuser Account${NC}"
echo "================================================"
echo ""
echo "Please enter details for the admin account:"
python manage.py createsuperuser

echo ""
echo "================================================"
echo -e "${BLUE}📹 Step 3: Setting up Video Conferencing App${NC}"
echo "================================================"
echo ""

cd "$SCRIPT_DIR/MyRemoteDeskVideoApp"

echo "Installing Node.js dependencies for Video App..."
npm install

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Video App dependencies installed${NC}"
else
    echo -e "${RED}✗ Error installing Video App dependencies${NC}"
fi

echo ""
echo "================================================"
echo -e "${BLUE}🖥️  Step 4: Setting up Desktop Monitoring App${NC}"
echo "================================================"
echo ""

cd "$SCRIPT_DIR/MyRemoteDeskDesktopApp"

echo "Installing Node.js dependencies for Desktop App..."
npm install

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Desktop App dependencies installed${NC}"
else
    echo -e "${RED}✗ Error installing Desktop App dependencies${NC}"
fi

# Install additional Python dependencies for desktop app
echo ""
echo "Installing additional Python packages for monitoring..."
pip install pillow psutil pygetwindow -q 2>/dev/null

echo ""
echo "================================================"
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo "================================================"
echo ""
echo "📝 Next Steps:"
echo ""
echo "1. Make the start script executable:"
echo "   chmod +x start_all_services.sh"
echo ""
echo "2. Start all services:"
echo "   ./start_all_services.sh"
echo ""
echo "   OR manually start each service:"
echo ""
echo "   Terminal 1 (Django):"
echo "   cd MyRemoteDeskWebApp"
echo "   source venv/bin/activate"
echo "   python manage.py runserver"
echo ""
echo "   Terminal 2 (Video):"
echo "   cd MyRemoteDeskVideoApp"
echo "   npm start"
echo ""
echo "   Terminal 3 (Desktop):"
echo "   cd MyRemoteDeskDesktopApp"
echo "   npm start"
echo ""
echo "3. Access your applications:"
echo "   • Django Web:    http://localhost:8000"
echo "   • Admin Panel:   http://localhost:8000/admin"
echo "   • Video App:     http://localhost:3000"
echo ""
echo -e "${BLUE}📖 For detailed documentation, see SETUP_GUIDE.md${NC}"
echo ""
echo "================================================"

