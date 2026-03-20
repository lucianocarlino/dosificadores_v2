# Guía de Despliegue - Dosificador

## Arquitectura de Despliegue

```
GitHub (main branch)
    ↓
Servidor Central (con internet)
    ↓ Webhook
Raspberry Pi (red local, sin internet)
    ↓ Docker
Aplicación con Supervisor
```

## Componentes

### 1. Servidor Central - Webhook Receiver

Archivo: `webhook_receiver.py`

```python
from flask import Flask, request
import subprocess
import paramiko
import os
import json
from datetime import datetime

app = Flask(__name__)

# Configuración
REPO_LOCAL = '/ruta/local/dosificadores_v2'
RASPBERRY_IP = '192.168.x.x'
RASPBERRY_USER = 'pi'
RASPBERRY_PASSWORD = 'tu_password'
RASPBERRY_PROJECT_PATH = '/home/pi/dosificadores'


@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json

    if data['ref'] == 'refs/heads/main':
        log_message = f"[{datetime.now()}] Webhook recibido - Iniciando despliegue"
        print(log_message)

        try:
            # 1. Actualizar la copia local desde GitHub
            print("[1/4] Actualizando repositorio local...")
            subprocess.run(['git', 'pull', 'origin', 'main'],
                           cwd=REPO_LOCAL, check=True)

            # 2. Conectar a la Raspberry Pi
            print("[2/4] Conectando a Raspberry Pi...")
            ssh = paramiko.SSHClient()
            ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh.connect(RASPBERRY_IP, username=RASPBERRY_USER, password=RASPBERRY_PASSWORD)

            # 3. Copiar archivos a la Raspberry
            print("[3/4] Copiando archivos a Raspberry Pi...")
            sftp = ssh.open_sftp()

            # Copiar Dockerfile
            sftp.put(os.path.join(REPO_LOCAL, 'Dockerfile'),
                     f'{RASPBERRY_PROJECT_PATH}/Dockerfile')

            # Copiar docker-compose.yml
            sftp.put(os.path.join(REPO_LOCAL, 'docker-compose.yml'),
                     f'{RASPBERRY_PROJECT_PATH}/docker-compose.yml')

            # Copiar requirements.txt
            sftp.put(os.path.join(REPO_LOCAL, 'requirements.txt'),
                     f'{RASPBERRY_PROJECT_PATH}/requirements.txt')

            # Copiar supervisord.conf
            sftp.put(os.path.join(REPO_LOCAL, 'supervisord.conf'),
                     f'{RASPBERRY_PROJECT_PATH}/supervisord.conf')

            # Copiar código (de forma recursiva)
            for root, dirs, files in os.walk(os.path.join(REPO_LOCAL, 'dosificador')):
                for file in files:
                    if not file.endswith('.pyc'):
                        local_path = os.path.join(root, file)
                        relative_path = os.path.relpath(local_path, REPO_LOCAL)
                        remote_path = os.path.join(RASPBERRY_PROJECT_PATH, relative_path)

                        # Crear directorio si no existe
                        remote_dir = os.path.dirname(remote_path)
                        try:
                            sftp.stat(remote_dir)
                        except IOError:
                            sftp.mkdir(remote_dir)

                        sftp.put(local_path, remote_path)

            sftp.close()

            # 4. Reconstruir y reiniciar contenedor Docker
            print("[4/4] Reconstruyendo imagen Docker e iniciando contenedor...")
            stdin, stdout, stderr = ssh.exec_command(
                f'cd {RASPBERRY_PROJECT_PATH} && docker-compose down && docker-compose up -d --build'
            )

            output = stdout.read().decode()
            error = stderr.read().decode()

            ssh.close()

            log_message = f"[{datetime.now()}] ✓ Despliegue completado exitosamente"
            print(log_message)

            return {
                'status': 'success',
                'message': 'Despliegue completado',
                'output': output,
                'timestamp': datetime.now().isoformat()
            }, 200

        except Exception as e:
            error_message = f"[{datetime.now()}] ✗ Error en despliegue: {str(e)}"
            print(error_message)
            return {
                'status': 'error',
                'message': str(e),
                'timestamp': datetime.now().isoformat()
            }, 500

    return {'status': 'ignored', 'message': 'No es rama main'}, 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
```

### 2. Dockerfile

Ubicación: `Dockerfile` (raíz del repositorio)

```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Instalar Supervisor y otras dependencias del sistema
RUN apt-get update && \
    apt-get install -y supervisor git && \
    rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código de la aplicación
COPY .. .

# Copiar configuración de Supervisor
COPY supervisord.conf /etc/supervisor/conf.d/supervisord.conf

# Crear directorio para logs
RUN mkdir -p /var/log/supervisor

# Exponer puerto si es necesario
# EXPOSE 8000

# Comando para iniciar Supervisor
CMD ["/usr/bin/supervisord", "-c", "/etc/supervisor/conf.d/supervisord.conf"]
```

### 3. docker-compose.yml

Ubicación: `docker-compose.yml` (raíz del repositorio)

```yaml
version: '3.8'

services:
  dosificadores:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: dosificadores_app
    restart: always
    volumes:
      - ./config:/app/config
      - ./logs:/var/log/supervisor
    environment:
      - PYTHONUNBUFFERED=1
    networks:
      - dosificadores_network
    # Descomentar si necesitas mapear puertos
    # ports:
    #   - "8000:8000"

networks:
  dosificadores_network:
    driver: bridge
```

### 4. supervisord.conf

Ubicación: `supervisord.conf` (raíz del repositorio)

```ini
[supervisord]
nodaemon=true
logfile=/var/log/supervisor/supervisord.log
pidfile=/var/run/supervisord.pid

[unix_http_server]
file=/var/run/supervisor.sock

[supervisorctl]
serverurl=unix:///var/run/supervisor.sock

[rpcinterface:supervisor]
supervisor.rpcinterface_factory = supervisor.rpcinterface:make_main_rpcinterface

[program:dosificadores]
command=python /app/dosificador/backend/main.py
autostart=true
autorestart=true
startsecs=10
stopasgroup=true
killasgroup=true
stderr_logfile=/var/log/supervisor/dosificadores.err.log
stdout_logfile=/var/log/supervisor/dosificadores.out.log
directory=/app
environment=PYTHONUNBUFFERED=1

; Configuración de logs
[unix_http_server]
file=/tmp/supervisor.sock

[supervisorctl]
serverurl=unix:////tmp/supervisor.sock

; Configuración del programa (si tienes múltiples procesos)
; [program:backend]
; command=python /app/dosificador/backend/main.py
; autostart=true
; autorestart=true
; 
; [program:frontend]
; command=python /app/dosificador/frontend/main.py
; autostart=true
; autorestart=true
```

### 5. .dockerignore

Ubicación: `.dockerignore` (raíz del repositorio)

```
.git
.gitignore
__pycache__
*.pyc
*.pyo
*.pyd
.Python
*.egg-info
dist
build
.env
.venv
.DS_Store
.idea
.vscode
*.log
.pytest_cache
```

### 6. requirements.txt

Ubicación: `requirements.txt` (raíz del repositorio)

```
supervisor==4.2.5
# ... resto de dependencias de tu proyecto
```

## Configuración en GitHub

### 1. Crear Webhook

1. Ve a tu repositorio → **Settings** → **Webhooks** → **Add webhook**
2. Payload URL: `http://tu-servidor-central:5000/webhook`
3. Content type: `application/json`
4. Eventos: Selecciona `Push events`
5. Activo: ✓

### 2. Verificación de Payload (opcional pero recomendado)

Agregar Secret en el webhook y validarlo en `webhook_receiver.py`:

```python
import hmac
import hashlib


def verify_github_signature(request_body, signature, secret):
    hash_object = hmac.new(secret.encode(), request_body, hashlib.sha256)
    expected_signature = 'sha256=' + hash_object.hexdigest()
    return hmac.compare_digest(expected_signature, signature)


@app.route('/webhook', methods=['POST'])
def webhook():
    signature = request.headers.get('X-Hub-Signature-256')
    if not verify_github_signature(request.data, signature, 'TU_SECRET'):
        return {'status': 'unauthorized'}, 401
    # ... resto del código
```

## Configuración en Raspberry Pi

### 1. Preparación inicial

```bash
# Actualizar sistema
sudo apt-get update && sudo apt-get upgrade -y

# Instalar Docker
curl -sSL https://get.docker.com | sh

# Instalar Docker Compose
sudo apt-get install docker-compose -y

# Agregar usuario pi a grupo docker
sudo usermod -aG docker pi

# Crear directorio del proyecto
mkdir -p /home/pi/dosificadores
```

### 2. Clonar el repositorio (primera vez)

```bash
cd /home/pi/dosificadores
git clone https://github.com/tu-usuario/tu-repo.git .
```

### 3. Primer despliegue manual

```bash
cd /home/pi/dosificadores
docker-compose up -d --build
```

### 4. Verificar estado

```bash
# Ver logs de Docker
docker-compose logs -f

# Ver estado de Supervisor dentro del contenedor
docker exec dosificadores_app supervisorctl status

# Verificar que el contenedor está corriendo
docker ps
```

## Flujo de Actualización

1. **Desarrollador** hace push a `main` en GitHub
2. **GitHub** envía webhook al servidor central
3. **Servidor central**:
    - Descarga cambios del repositorio
    - Copia archivos a Raspberry Pi
    - Ejecuta `docker-compose up -d --build`
4. **Docker** en Raspberry:
    - Reconstruye imagen con código actualizado
    - Inicia Supervisor
    - Supervisor mantiene el programa corriendo y lo reinicia si falla

## Monitoreo y Debugging

```bash
# Dentro del contenedor
docker exec -it dosificadores_app bash

# Ver logs de Supervisor
docker exec dosificadores_app supervisorctl tail dosificadores

# Ver logs de Docker
docker logs -f dosificadores_app

# Reiniciar programa desde Supervisor
docker exec dosificadores_app supervisorctl restart dosificadores

# Ver estado general
docker exec dosificadores_app supervisorctl status
```

## Posibles problemas y soluciones

### 1. Conexión SSH falla

- Verificar IP y credenciales en `webhook_receiver.py`
- Configurar SSH con clave pública si es posible

### 2. Docker no tiene espacio

```bash
docker system prune -a
```

### 3. El programa se reinicia constantemente

- Revisar logs: `docker logs -f dosificadores_app`
- Verificar configuración en `supervisord.conf`

### 4. Cambios no se ven reflejados

- Asegurar que el webhook se disparó (revisar logs del servidor central)
- Verificar que `docker-compose up -d --build` se ejecutó

## Próximos pasos

- [ ] Configurar webhook en GitHub
- [ ] Instalar Docker en Raspberry Pi
- [ ] Configurar SSH en Raspberry Pi
- [ ] Desplegar primera versión manual
- [ ] Prueba de despliegue automático con push
- [ ] Configurar monitoreo y alertas

