# setup.ps1

Write-Host "--- SkinAI Setup: Starting Installation ---" -ForegroundColor Cyan

# 1. Setup Python Virtual Environment
Write-Host "`n[1/3] Setting up Python Virtual Environment..." -ForegroundColor Yellow
python -m venv venv
.\venv\Scripts\Activate.ps1
Write-Host "Installing Python dependencies..." -ForegroundColor Gray
pip install -r requirements.txt

# 2. Setup Node.js Dependencies
Write-Host "`n[2/3] Installing Frontend Dependencies (Node.js)..." -ForegroundColor Yellow
npm install

# 3. Final Check
Write-Host "`n[3/3] Setup Complete!" -ForegroundColor Green
Write-Host "To start the frontend, run: npm run dev" -ForegroundColor Cyan
Write-Host "To run the backend inference simulation, run: python backend/inference.py" -ForegroundColor Cyan
