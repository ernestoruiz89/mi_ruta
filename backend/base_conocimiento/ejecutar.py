from app import crear_aplicacion


aplicacion = crear_aplicacion()


if __name__ == "__main__":
    aplicacion.run(host="127.0.0.1", port=5001, use_reloader=False)
