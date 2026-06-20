# ⚙️ Instalación de Docker Desktop para NeuroImaging Platform

## 📋 Paso 1: Instalar Docker Desktop

1. **Descargar Docker Desktop:**
   ```
   https://www.docker.com/products/docker-desktop/download
   ```

2. **Instalar:**
   - Ejecutar el instalador como administrador
   - Aceptar los términos
   - Reiniciar si es necesario

3. **Iniciar Docker Desktop:**
   - Esperar a que se inicien los contenedores (Docker Engine)
   - Ver el icono de Docker en la bandeja del sistema

---

## 🔍 Paso 2: Verificar Instalación

```powershell
# Abrir una nueva terminal PowerShell
docker --version
docker-compose --version

# Listar contenedores
docker ps
```

---

## 📦 Paso 3: Configurar Variables de Entorno

```bash
# Crear archivo .env
cd backend
copy .env.example .env

# Editar archivo .env con tus credenciales:
# - DATABASE_URL
# - DATABASE_ASYNC_URL
# - REDIS_URL
# - SECRET_KEY
```

**Generar SECRET_KEY:**
```python
import secrets
print(secrets.token_hex(32))
```

---

## 🐳 Paso 4: Iniciar Infraestructura

```bash
# Iniciar PostgreSQL y Redis
cd ..
docker-compose up postgres redis -d

# O iniciar todo
docker-compose up -d
```

---

## ✅ Paso 5: Verificar que todo funciona

```bash
# Ver estado de contenedores
docker-compose ps

# Ejecutar migraciones
cd backend
alembic upgrade head

# Verificar API
curl http://localhost:8000/docs
```

---

## 🔧 Alternativas si no quieres Docker Desktop

### **Usar WSL2 + Docker:**
```powershell
# Instalar WSL2
winget install Microsoft.WindowsSubsystem
winget install Docker.DockerDesktop

# Iniciar WSL
wsl --status
```

### **Usar Docker Toolbox (Windows antiguo):**
1. Descargar Docker Toolbox
2. Instalar VirtualBox + Docker Machine
3. Crear máquina Docker

### **Usar PostgreSQL y Redis natos de Windows:**
```powershell
# PostgreSQL vía Scoop
scoop install postgresql

# O vía Chocolatey
choco install postgresql

# Redis
choco install redis
```

---

## 📞 ¿Problemas?

Si encuentras errores:

1. **Docker no inicia:** Verifica que Hyper-V/WSL2 está activo
2. **Puertos ocupados:** Verifica que 5432, 6379, 8000 están libres
3. **Credenciales incorrectas:** Edita `backend/.env`

---

## 🎯 Próximos Pasos (una vez Docker listo)

```bash
# 1. Iniciar DB y Cache
docker-compose up postgres redis -d

# 2. Migraciones
cd backend
alembic upgrade head

# 3. Probar API
uvicorn app.main:app --reload

# 4. Ejecutar tests
pytest
```

---

## 📝 Notas

- **Tiempo de instalación:** 5-10 minutos
- **Requisito:** Windows 10/11 Pro o superior
- **RAM recomendada:** 8GB mínimo
- **Espacio en disco:** 20GB mínimo
