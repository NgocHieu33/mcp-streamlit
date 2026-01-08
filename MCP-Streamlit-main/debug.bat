@echo off
echo ================================================
echo     Quick Debug & Status Check
echo ================================================

echo.
echo [1] Container Status:
docker-compose ps

echo.
echo [2] PostgreSQL Health Check:
docker-compose exec postgres pg_isready -U postgres -d postgres

echo.
echo [3] Network Connectivity Test:
docker-compose exec llama-mcp-streamlit nc -zv postgres 5432

echo.
echo [4] Recent Application Logs:
docker-compose logs --tail=30 llama-mcp-streamlit

echo.
echo [5] Recent Database Logs:
docker-compose logs --tail=20 postgres

echo.
echo ================================================
echo     Debug Commands
echo ================================================
echo To view full logs: docker-compose logs -f [service_name]
echo To restart a service: docker-compose restart [service_name]
echo To rebuild: docker-compose build --no-cache [service_name]
echo To stop all: docker-compose down
echo.

pause
