#!/bin/bash
# SmartPharma Quick Start Script

echo "🚀 SmartPharma Quick Start"
echo "=========================="

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found, creating from .env.example...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✅ .env created. Please review and update if needed.${NC}"
fi

# Ask user for setup mode
echo ""
echo -e "${BLUE}Choose setup mode:${NC}"
echo "1) Docker (recommended)"
echo "2) Local development"
read -p "Enter choice (1 or 2): " choice

if [ "$choice" = "1" ]; then
    echo ""
    echo -e "${BLUE}Starting with Docker Compose...${NC}"
    docker-compose up -d
    
    sleep 5
    
    echo -e "${BLUE}Running database migrations...${NC}"
    docker-compose exec -T backend python -m alembic upgrade head
    
    echo ""
    echo -e "${GREEN}✅ Services started successfully!${NC}"
    echo ""
    echo -e "${BLUE}Access points:${NC}"
    echo "  Frontend:  http://localhost:5173"
    echo "  Backend:   http://localhost:8000"
    echo "  API Docs:  http://localhost:8000/docs"
    echo ""
    echo -e "${BLUE}View logs with: docker-compose logs -f${NC}"

elif [ "$choice" = "2" ]; then
    echo ""
    echo -e "${BLUE}Local development setup...${NC}"
    echo ""
    
    # Backend setup
    echo -e "${BLUE}Setting up backend...${NC}"
    cd backend
    
    if [ ! -d "venv" ]; then
        echo "Creating virtual environment..."
        python3 -m venv venv
    fi
    
    source venv/bin/activate
    pip install -r requirements.txt
    
    echo -e "${GREEN}✅ Backend dependencies installed${NC}"
    
    # Frontend setup
    cd ../frontend
    echo -e "${BLUE}Setting up frontend...${NC}"
    npm install
    echo -e "${GREEN}✅ Frontend dependencies installed${NC}"
    
    cd ..
    echo ""
    echo -e "${GREEN}✅ Setup complete!${NC}"
    echo ""
    echo -e "${BLUE}Next steps (in separate terminals):${NC}"
    echo "1. Backend: cd backend && source venv/bin/activate && python -m uvicorn app.main:app --reload"
    echo "2. Frontend: cd frontend && npm run dev"
    echo ""
    
else
    echo "Invalid choice"
    exit 1
fi

echo -e "${BLUE}For more information, see SETUP_GUIDE.md${NC}"
