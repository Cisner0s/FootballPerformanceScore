import subprocess
import os

def ejecutar_sql(usuario, contrasena, archivo_sql):
    if not os.path.exists(archivo_sql):
        print(f"El archivo {archivo_sql} no existe. Verifica la ruta.")
        return

    comando = f"mysql -u {usuario} -p{contrasena} < {archivo_sql}"
    try:
        subprocess.run(comando, shell=True, check=True)
        print("Base de datos creada exitosamente.")
    except subprocess.CalledProcessError as e:
        print(f"Error al ejecutar el archivo SQL: {e}")

if __name__ == "__main__":
    print("Configuración para crear la base de datos")
    usuario = input("Usuario de MySQL: ")
    contrasena = input("Contraseña de MySQL: ")
    archivo_sql = "data/DatabaseCreationScript.sql" 
    
    ejecutar_sql(usuario, contrasena, archivo_sql)
