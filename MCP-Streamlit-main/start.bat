@echo off
echo ================================================
echo     MCP-Streamlit Docker Startup Script
echo ================================================

echo.
echo [1/5] Cleaning up old containers and volumes...
docker-compose down -v

echo.
echo [2/5] Building Docker images (this may take a few minutes)...
docker-compose build --no-cache

echo.
echo [3/5] Starting PostgreSQL database...
docker-compose up postgres -d

echo.
echo [4/5] Waiting for database to be ready (30 seconds)...
timeout /t 30 /nobreak > nul

echo.
echo [5/5] Starting Streamlit application...
docker-compose up llama-mcp-streamlit -d

echo.
echo ================================================
echo     Startup Complete!
echo ================================================
echo.
echo Services:
echo   - Streamlit App: http://localhost:8501
echo   - PostgreSQL: localhost:5433
echo   - pgAdmin: http://localhost:5050 (optional)
echo.
echo To view logs: docker-compose logs -f
echo To stop: docker-compose down
echo.

echo Checking container status:
docker-compose ps

echo.
echo Viewing recent logs:
docker-compose logs --tail=20 llama-mcp-streamlit

pause
