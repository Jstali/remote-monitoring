#!/bin/bash

# MyRemoteDesk - Start All Services Script
# This script starts all components of the MyRemoteDesk application

echo "================================================"
echo "🚀 MyRemoteDesk - Starting All Services"
echo "================================================"
echo ""

# Get the directory where the script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"

# Color codes for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if PostgreSQL is running
echo "📊 Checking PostgreSQL status..."
if command -v psql &> /dev/null; then
    if pg_isready -q; then
        echo -e "${GREEN}✓ PostgreSQL is running${NC}"
    else
        echo -e "${YELLOW}⚠ PostgreSQL is not running. Starting...${NC}"
        if [[ "$OSTYPE" == "darwin"* ]]; then
            brew services start postgresql
        elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
            sudo systemctl start postgresql
        fi
        sleep 2
    fi
else
    echo -e "${RED}✗ PostgreSQL is not installed${NC}"
    exit 1
fi

echo ""
echo "================================================"
echo "Starting services in separate terminal windows..."
echo "================================================"
echo ""

# For macOS - using Terminal.app
if [[ "$OSTYPE" == "darwin"* ]]; then
    
    # Start Django Web App
    echo -e "${GREEN}1. Starting Django Web Application...${NC}"
    osascript <<END
        tell application "Terminal"
            do script "cd '$SCRIPT_DIR/MyRemoteDeskWebApp' && echo '🌐 Starting Django Web App...' && python manage.py runserver"
            activate
        end tell
END
    sleep 2

    # Start Video App
    echo -e "${GREEN}2. Starting Video Conferencing App...${NC}"
    osascript <<END
        tell application "Terminal"
            do script "cd '$SCRIPT_DIR/MyRemoteDeskVideoApp' && echo '📹 Starting Video App...' && npm start"
        end tell
END
    sleep 2

    # Start Desktop App
    echo -e "${GREEN}3. Starting Desktop Monitoring App...${NC}"
    osascript <<END
        tell application "Terminal"
            do script "cd '$SCRIPT_DIR/MyRemoteDeskDesktopApp' && echo '🖥️  Starting Desktop App...' && npm start"
        end tell
END

# For Linux - using gnome-terminal or xterm
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    
    # Check which terminal emulator is available
    if command -v gnome-terminal &> /dev/null; then
        TERM_CMD="gnome-terminal --"
    elif command -v xterm &> /dev/null; then
        TERM_CMD="xterm -e"
    else
        echo -e "${RED}No suitable terminal emulator found${NC}"
        exit 1
    fi

    # Start Django Web App
    echo -e "${GREEN}1. Starting Django Web Application...${NC}"
    $TERM_CMD bash -c "cd '$SCRIPT_DIR/MyRemoteDeskWebApp' && echo '🌐 Starting Django Web App...' && python manage.py runserver; exec bash" &
    sleep 2

    # Start Video App
    echo -e "${GREEN}2. Starting Video Conferencing App...${NC}"
    $TERM_CMD bash -c "cd '$SCRIPT_DIR/MyRemoteDeskVideoApp' && echo '📹 Starting Video App...' && npm start; exec bash" &
    sleep 2

    # Start Desktop App
    echo -e "${GREEN}3. Starting Desktop Monitoring App...${NC}"
    $TERM_CMD bash -c "cd '$SCRIPT_DIR/MyRemoteDeskDesktopApp' && echo '🖥️  Starting Desktop App...' && npm start; exec bash" &

fi

echo ""
echo "================================================"
echo -e "${GREEN}✓ All services are starting!${NC}"
echo "================================================"
echo ""
echo "📱 Access your applications at:"
echo "   • Django Web App:      http://localhost:8000"
echo "   • Admin Panel:         http://localhost:8000/admin"
echo "   • Video Conferencing:  http://localhost:3000"
echo "   • Desktop App:         Electron GUI Window"
echo ""
echo "⚠️  To stop all services, close the terminal windows or press Ctrl+C in each"
echo ""
echo "================================================"

