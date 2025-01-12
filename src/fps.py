import os

def run_script(option):
    if option == "1":
        # Ejecutar el scraper
        script_path = os.path.join("data_extraction", "main_pipeline.py")
        os.system(f"python {script_path}")
    elif option == "2":
        # Ejecutar el Data Selector de consola
        script_path = os.path.join("match_management", "main.py")
        os.system(f"python {script_path}")
    elif option == "3":
        # Ejecutar el Data Selector con UI
        script_path = os.path.join("match_management", "app", "main_window.py")
        os.system(f"python {script_path}")
    else:
        print("Opción no válida. Por favor, elige una opción del menú.")


def main():
    while True:
        print("\nElige qué deseas ejecutar:")
        print("1. Scraper (main_pipeline.py)")
        print("2. Data Selector de consola (main.py)")
        print("3. Data Selector con UI (main_window.py)")
        print("4. Salir")

        option = input("Introduce el número de la opción: ")

        if option == "4":
            print("Saliendo del programa...")
            break
        else:
            run_script(option)


if __name__ == "__main__":
    main()
