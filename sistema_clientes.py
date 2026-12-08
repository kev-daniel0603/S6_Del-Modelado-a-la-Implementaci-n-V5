import csv
import os
import re
from typing import List, Optional


class Cliente:
    def __init__(self, id: int, nombre: str, email: str, ciudad: str, edad: int):
        self.__id: int = id
        self.__nombre: str = nombre
        self.__email: str = email
        self.__ciudad: str = ciudad
        self.__edad: int = edad

    def getId(self) -> int:
        return self.__id

    def getNombre(self) -> str:
        return self.__nombre

    def getEmail(self) -> str:
        return self.__email

    def getCiudad(self) -> str:
        return self.__ciudad

    def getEdad(self) -> int:
        return self.__edad

    def toString(self) -> str:
        return (
            f"ID: {self.__id:<5} | Nombre: {self.__nombre:<18} | "
            f"Email: {self.__email:<28} | Ciudad: {self.__ciudad:<12} | Edad: {self.__edad}"
        )


class ErrorRegistro:
    def __init__(self, numeroLinea: int, contenidoLinea: str, motivo: str):
        self.__numeroLinea: int = numeroLinea
        self.__contenidoLinea: str = contenidoLinea
        self.__motivo: str = motivo

    def toString(self) -> str:
        return f"[Línea {self.__numeroLinea:<4}] {self.__motivo:<36} -> {self.__contenidoLinea}"


class CargadorCSV:
    def __init__(self):
        self.__idsRegistrados = set()

    def __esEmailValido(self, email: str) -> bool:
        patron = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
        return re.match(patron, email) is not None

    def __parsearYValidarLinea(self, columnas: List[str], numeroLinea: int) -> Cliente:
        if len(columnas) < 5:
            raise ValueError(f"Columnas insuficientes ({len(columnas)})")

        if len(columnas) > 6:
            raise ValueError(f"Exceso de columnas ({len(columnas)})")

        if len(columnas) == 6 and columnas[5].strip() != "":
            raise ValueError(f"Columna 'extra' inválida ('{columnas[5].strip()}')")

        id_str, nombre, email, ciudad, edad_str = [col.strip() for col in columnas[:5]]

        if not id_str or not nombre or not email or not ciudad or not edad_str:
            raise ValueError("Uno o más campos obligatorios vacíos")

        try:
            id_cliente = int(id_str)
            if id_cliente <= 0:
                raise ValueError("El ID debe ser positivo")
        except ValueError:
            raise ValueError(f"ID no numérico ('{id_str}')")

        if id_cliente in self.__idsRegistrados:
            raise ValueError(f"ID duplicado ({id_cliente})")

        if not self.__esEmailValido(email):
            raise ValueError(f"Email inválido ('{email}')")

        try:
            edad = int(edad_str)
            if edad <= 0 or edad > 120:
                raise ValueError(f"Edad fuera de rango ({edad})")
        except ValueError:
            raise ValueError(f"Edad no numérica ('{edad_str}')")

        self.__idsRegistrados.add(id_cliente)
        return Cliente(id_cliente, nombre, email, ciudad, edad)

    def cargarArchivo(
        self,
        rutaArchivo: str,
        clientesValidos: List[Cliente],
        erroresDetectados: List[ErrorRegistro],
    ) -> None:
        self.__idsRegistrados.clear()
        clientesValidos.clear()
        erroresDetectados.clear()

        if not os.path.exists(rutaArchivo):
            raise FileNotFoundError(f"No se encontró el archivo: {rutaArchivo}")

        with open(rutaArchivo, mode="r", encoding="utf-8", errors="replace") as archivo:
            lector = csv.reader(archivo)
            for numeroLinea, columnas in enumerate(lector, start=1):
                if numeroLinea == 1 and columnas and columnas[0].strip().lower() == "id":
                    continue

                contenidoCrudo = ",".join(columnas)
                try:
                    cliente = self.__parsearYValidarLinea(columnas, numeroLinea)
                    clientesValidos.append(cliente)
                except ValueError as ex:
                    erroresDetectados.append(
                        ErrorRegistro(numeroLinea, contenidoCrudo, str(ex))
                    )


class GestorClientes:
    def __init__(self):
        self.__clientes: List[Cliente] = []
        self.__errores: List[ErrorRegistro] = []
        self.__cargador: CargadorCSV = CargadorCSV()

    def cargarDatos(self, rutaArchivo: str) -> None:
        self.__cargador.cargarArchivo(rutaArchivo, self.__clientes, self.__errores)

    def buscarPorId(self, id: int) -> Optional[Cliente]:
        for cliente in self.__clientes:
            if cliente.getId() == id:
                return cliente
        return None

    def listarPorCiudad(self, ciudad: str) -> List[Cliente]:
        ciudadBuscada = ciudad.strip().lower()
        return [
            cliente
            for cliente in self.__clientes
            if cliente.getCiudad().lower() == ciudadBuscada
        ]

    def listarOrdenadosPorEdad(self) -> List[Cliente]:
        return sorted(self.__clientes, key=lambda c: c.getEdad())

    def obtenerTotalClientes(self) -> int:
        return len(self.__clientes)

    def obtenerErrores(self) -> List[ErrorRegistro]:
        return list(self.__errores)


class InterfazConsola:
    def __init__(self):
        self.__gestor: GestorClientes = GestorClientes()

    def mostrarListaClientes(self, lista: List[Cliente]) -> None:
        if not lista:
            print(">> No se encontraron clientes con los criterios indicados.")
            return
        print(f"\n--- Mostrando {len(lista)} cliente(s) ---")
        for cliente in lista:
            print(cliente.toString())

    def mostrarMenu(self) -> None:
        print("\n==============================================")
        print("      SISTEMA DE GESTIÓN DE CLIENTES (CSV)    ")
        print("==============================================")
        print("1. Buscar cliente por ID")
        print("2. Listar clientes por ciudad")
        print("3. Listar clientes ordenados por edad (menor a mayor)")
        print("4. Ver reporte de registros inválidos ignorados")
        print("5. Salir")

    def procesarOpcion(self, opcion: str) -> bool:
        if opcion == "1":
            try:
                id_buscado = int(input("Ingrese el ID del cliente (ej. 1215): ").strip())
                cliente = self.__gestor.buscarPorId(id_buscado)
                if cliente:
                    print("\n>> Cliente encontrado:")
                    print(cliente.toString())
                else:
                    print(f">> No existe un cliente válido con ID {id_buscado}.")
            except ValueError:
                print(">> Error: Debe ingresar un número entero válido para el ID.")

        elif opcion == "2":
            ciudad = input(
                "Ingrese la ciudad (Quito, Guayaquil, Cuenca, Loja, Manta, Ambato, Riobamba, Portoviejo): "
            ).strip()
            resultados = self.__gestor.listarPorCiudad(ciudad)
            self.mostrarListaClientes(resultados)

        elif opcion == "3":
            ordenados = self.__gestor.listarOrdenadosPorEdad()
            self.mostrarListaClientes(ordenados)

        elif opcion == "4":
            errores = self.__gestor.obtenerErrores()
            print(f"\n--- Reporte de Errores Detectados ({len(errores)} registros) ---")
            for err in errores:
                print(err.toString())

        elif opcion == "5":
            print("Cerrando sistema. No se realizaron modificaciones sobre 'clientes.csv'.")
            return False

        else:
            print(">> Opción no válida. Intente nuevamente.")

        return True

    def iniciar(self) -> None:
        ruta = "clientes.csv"
        try:
            self.__gestor.cargarDatos(ruta)
            print(f"Carga completada exitosamente desde '{ruta}'.")
            print(f" -> Registros válidos cargados: {self.__gestor.obtenerTotalClientes()}")
            print(f" -> Registros inválidos ignorados/reportados: {len(self.__gestor.obtenerErrores())}")
        except FileNotFoundError as e:
            print(f"Error crítico: {e}")
            return

        ejecutando = True
        while ejecutando:
            self.mostrarMenu()
            opcion = input("Seleccione una opción: ").strip()
            ejecutando = self.procesarOpcion(opcion)


if __name__ == "__main__":
    app = InterfazConsola()
    app.iniciar()