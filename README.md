Práctica: Sonido estéreo y ficheros WAVE
Nombre: Pedro Muñoz Álvarez

Descripción
Este módulo de Python proporciona herramientas para la manipulación de ficheros de audio en formato WAVE, centrándose en el manejo de canales estéreo y técnicas de codificación para compatibilidad monofónica. Se ha desarrollado utilizando exclusivamente la biblioteca struct para el manejo de datos binarios, cumpliendo con las restricciones de no utilizar librerías de audio externas.

El proyecto permite:

Extraer canales individuales de un fichero estéreo o generar la semisuma/semidiferencia.

Combinar dos ficheros monofónicos en uno estéreo.

Codificar señales estéreo en un contenedor de 32 bits para ocultar la señal de diferencia en los bits menos significativos.

Código desarrollado
Código de estereo2mono()
Python
def estereo2mono(ficEste, ficMono, canal=2):
    """Convierte de estéreo a mono."""
    with open(ficEste, 'rb') as f_in, open(ficMono, 'wb') as f_out:
        h = leer_cabecera(f_in)
        muestras = struct.unpack(f"<{h['size']//2}h", f_in.read())
        L, R = muestras[0::2], muestras[1::2]
        if canal == 0: res = L
        elif canal == 1: res = R
        elif canal == 2: res = [(l + r) // 2 for l, r in zip(L, R)]
        elif canal == 3: res = [(l - r) // 2 for l, r in zip(L, R)]
        f_out.write(crear_cabecera(1, h['rate'], 16, len(res)))
        f_out.write(struct.pack(f"<{len(res)}h", *res))
Código de mono2estereo()
Python
def mono2estereo(ficIzq, ficDer, ficEste):
    """Junta dos mono en un estéreo."""
    with open(ficIzq, 'rb') as f_izq, open(ficDer, 'rb') as f_der, open(ficEste, 'wb') as f_out:
        h = leer_cabecera(f_izq)
        L = struct.unpack(f"<{h['size']//2}h", f_izq.read())
        R = struct.unpack(f"<{leer_cabecera(f_der)['size']//2}h", f_der.read())
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(crear_cabecera(2, h['rate'], 16, len(L)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))
Código de codEstereo()
Python
def codEstereo(ficEste, ficCod):
    """Codifica estéreo de 16 bits en mono de 32 bits."""
    with open(ficEste, 'rb') as f_in, open(ficCod, 'wb') as f_out:
        h = leer_cabecera(f_in)
        muestras = struct.unpack(f"<{h['size']//2}h", f_in.read())
        L, R = muestras[0::2], muestras[1::2]
        S = [(l + r) // 2 for l, r in zip(L, R)]
        D = [(l - r) // 2 for l, r in zip(L, R)]
        
        # Combinamos S y D en 32 bits
        cod_raw = [((s & 0xFFFF) << 16) | (d & 0xFFFF) for s, d in zip(S, D)]
        
        f_out.write(crear_cabecera(1, h['rate'], 32, len(cod_raw)))
        f_out.write(struct.pack(f"<{len(cod_raw)}I", *cod_raw))
Código de decEstereo()
Python
def decEstereo(ficCod, ficEste):
    """Decodifica de 32 bits a estéreo de 16 bits."""
    with open(ficCod, 'rb') as f_in, open(ficEste, 'wb') as f_out:
        h = leer_cabecera(f_in)
        muestras_32 = struct.unpack(f"<{h['size']//4}I", f_in.read())
        
        # Extraemos S y D y recuperamos el signo de 16 bits usando 'h'
        S = [struct.unpack('<h', struct.pack('<H', (m >> 16) & 0xFFFF))[0] for m in muestras_32]
        D = [struct.unpack('<h', struct.pack('<H', m & 0xFFFF))[0] for m in muestras_32]
        
        L = [s + d for s, d in zip(S, D)]
        R = [s - d for s, d in zip(S, D)]
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(crear_cabecera(2, h['rate'], 16, len(S)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))# APA-T5
