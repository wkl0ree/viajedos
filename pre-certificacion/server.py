
from base import create_app


# Crear la instancia de la aplicación desde base.create_app()
app = create_app()


#Punto de entrada principal de la aplicación Flask
#Crear la instancia de la app y la ejecuta.


if __name__ == "__main__":
    #Ejecuta la aplicación en modo debug para desarrollo.
    app.run(port=5041, debug=True)



    #En el port coloquen 5000 + el  numero de lista.
