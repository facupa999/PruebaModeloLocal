# =============================================================================
# NeuroImaging Platform - Python Environment
# =============================================================================

# =============================================================================
# Instalación de dependencias
# =============================================================================

# 1. Instalar dependencias principales
pip install -r requirements.txt

# 2. Instalar dependencias de desarrollo
pip install -r requirements-dev.txt

# =============================================================================
# Opcional: Instalar con pip (si no usas virtualenv)
# =============================================================================
# pip install -r requirements.txt

# =============================================================================
# Verificar instalación
# =============================================================================
python -c "import fastapi; import sqlalchemy; import redis; print('All dependencies installed successfully!')"

# =============================================================================
# Crear virtual environment (opcional)
# =============================================================================
# python -m venv venv
# source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate     # Windows

# =============================================================================
# Instalar dependencias en venv
# =============================================================================
# pip install -r requirements.txt

# =============================================================================
# Activar virtualenv y instalar
# =============================================================================
# source venv/bin/activate
# pip install -r requirements.txt
# deactivate
