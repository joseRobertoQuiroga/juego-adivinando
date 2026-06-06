import logging

from database import init_db, get_connection
from models import Career, Keyword

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

def seed():
    logger.info("Sembrando datos iniciales...")
    init_db()

    careers_data = [
        {
            'name': 'Ingeniería en Sistemas',
            'description': 'Tecnología, programación y desarrollo de software',
            'keywords': [
                ('ALGORITMO', 'Secuencia de pasos para resolver un problema', 'facil'),
                ('VARIABLE', 'Espacio de memoria que almacena un valor', 'facil'),
                ('BUCLE', 'Estructura que repite un bloque de código', 'facil'),
                ('FUNCION', 'Bloque de código reutilizable con un propósito', 'facil'),
                ('HERENCIA', 'Mecanismo de POO donde una clase deriva de otra', 'medio'),
                ('COMPILADOR', 'Traduce código fuente a código máquina', 'medio'),
                ('SINTAXIS', 'Reglas que definen la estructura del código', 'medio'),
                ('ARREGLO', 'Colección ordenada de elementos del mismo tipo', 'medio'),
                ('RECURSIVIDAD', 'Técnica donde una función se llama a sí misma', 'dificil'),
                ('POLIMORFISMO', 'Capacidad de un objeto de tomar múltiples formas', 'dificil'),
                ('ABSTRACCION', 'Ocultar detalles complejos mostrando solo lo esencial', 'dificil'),
                ('ENCAPSULAR', 'Ocultar datos internos de un objeto protegiéndolos', 'dificil'),
            ]
        },
        {
            'name': 'Gastronomía',
            'description': 'Arte culinario, cocina y alimentación',
            'keywords': [
                ('CEBOLLA', 'Ingrediente base para sofritos y guisos', 'facil'),
                ('SALTEAR', 'Cocinar rápidamente con aceite a fuego alto', 'facil'),
                ('HERVIR', 'Cocinar alimentos en líquido a punto de ebullición', 'facil'),
                ('HORNEAR', 'Cocinar alimentos mediante calor seco en un horno', 'facil'),
                ('CARAMELO', 'Azúcar derretida hasta obtener color dorado', 'medio'),
                ('EMULSION', 'Mezcla de dos líquidos que no se disuelven', 'medio'),
                ('MARINAR', 'Reposar alimentos en líquido aromático antes de cocinar', 'medio'),
                ('REDUCIR', 'Concentrar un líquido cociéndolo para evaporar agua', 'medio'),
                ('MAILLARD', 'Reacción química que dora los alimentos al cocinar', 'dificil'),
                ('CONFITAR', 'Cocinar lentamente en grasa a baja temperatura', 'dificil'),
                ('FLAMBEAR', 'Rociar con alcohol y prender fuego para dar sabor', 'dificil'),
                ('JULIANA', 'Corte de verduras en tiras finas y alargadas', 'dificil'),
            ]
        },
        {
            'name': 'Ingeniería Comercial',
            'description': 'Negocios, finanzas y gestión empresarial',
            'keywords': [
                ('MERCADO', 'Lugar donde se encuentran oferta y demanda', 'facil'),
                ('PRECIO', 'Valor monetario asignado a un bien o servicio', 'facil'),
                ('DEMANDA', 'Cantidad de bienes que los consumidores desean', 'facil'),
                ('AHORRO', 'Parte del ingreso no gastada reservada para futuro', 'facil'),
                ('LIQUIDEZ', 'Capacidad de convertir activos en efectivo', 'medio'),
                ('FIDELIDAD', 'Lealtad de un cliente hacia una marca', 'medio'),
                ('INFLACION', 'Aumento generalizado de precios en una economía', 'medio'),
                ('DIVIDENDO', 'Parte de las ganancias repartida a accionistas', 'medio'),
                ('DEPRECIAR', 'Pérdida de valor de un activo con el tiempo', 'dificil'),
                ('RENTABILIDAD', 'Capacidad de generar ganancias sobre inversión', 'dificil'),
                ('AMORTIZAR', 'Reducir gradualmente una deuda mediante pagos', 'dificil'),
                ('SOLVENCIA', 'Capacidad de una empresa para pagar sus deudas', 'dificil'),
            ]
        },
    ]

    conn = get_connection()
    existing = conn.execute("SELECT COUNT(*) FROM careers").fetchone()[0]
    if existing > 0:
        logger.info("Ya hay datos en la base, se omite seed")
        conn.close()
        return
    conn.close()

    for cd in careers_data:
        career = Career(name=cd['name'], description=cd['description'])
        career.save()
        logger.info(f"Carrera creada: {career.name} (ID={career.id})")
        for word, context, level in cd['keywords']:
            kw = Keyword(word=word, context=context, level=level, career_id=career.id)
            kw.save()
            logger.info(f"  Palabra: {kw.word} ({kw.level})")

    logger.info("Seed completado exitosamente")

if __name__ == '__main__':
    seed()
