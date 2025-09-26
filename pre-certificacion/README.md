Compañero de Viaje - 

1) Crear y activar entorno virtual
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

2) Instalar dependencias
   pip install -r requirements.txt

3) Inicializar la base de datos (solo la primera vez)
   python -c "from app import db; db.create_all()"

4) Ejecutar la app
   $env:FLASK_APP='app.py'; flask run

