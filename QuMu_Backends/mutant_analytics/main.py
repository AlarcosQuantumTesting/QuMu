#!/usr/bin/env python3

import uvicorn
import os
from dotenv import load_dotenv

# Cargar .env al inicio
load_dotenv()

def main():
    """
    Inicia el servidor FastAPI con la configuración por defecto
    """
    # Configuración del servidor
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8503"))
    reload = os.getenv("RELOAD", "False").lower() in ("true", "1", "yes")
    
    print(f"""
    ╔════════════════════════════════════════════════╗
    ║     Mutation Analytics API Server              ║
    ║     Version 1.0.0                              ║
    ╚════════════════════════════════════════════════╝
          
    Iniciando servidor en http://{host}:{port}
    """)
    
    # Iniciar el servidor
    uvicorn.run(
        "app.app:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )

if __name__ == "__main__":
    main()
