Sonido estéreo y ficheros WAVE
Nom i cognoms
[!Important]
Introduzca a continuación su nombre y apellidos:

Pedro Muñoz Álvarez

Entrega
Fichero estereo.py
Python
"""
Nombre y apellidos: Pedro Muñoz Álvarez
Descripción: Módulo para el manejo de canales estéreo y codificación
             semisuma/semidiferencia en ficheros WAVE usando struct.
"""

import struct

def _leer_cabecera(f):
    """Lee y valida la cabecera WAVE manejando posibles chunks adicionales."""
    f.seek(0)
    if f.read(4) != b'RIFF':
        raise ValueError("El fichero no es un formato RIFF válido.")
    f.read(4)
    if f.read(4) != b'WAVE':
        raise ValueError("El formato no es WAVE.")

    fmt = None
    data_pos = None
    data_size = None

    while True:
        chunk_id = f.read(4)
        if not chunk_id: break
        chunk_size = struct.unpack('<I', f.read(4))[0]
        if chunk_id == b'fmt ':
            datos = struct.unpack('<HHIIHH', f.read(16))
            fmt = {'format': datos[0], 'channels': datos[1], 'rate': datos[2], 'bits': datos[5]}
            if chunk_size > 16: f.seek(chunk_size - 16, 1)
        elif chunk_id == b'data':
            data_pos = f.tell()
            data_size = chunk_size
            break
        else:
            f.seek(chunk_size, 1)

    if not fmt or not data_pos:
        raise ValueError("No se encontraron los subcachos necesarios (fmt o data).")
    return fmt, data_pos, data_size

def _crear_cabecera(num_canales, sample_rate, bits_per_sample, num_muestras):
    """Genera una cabecera WAVE PCM estándar de 44 bytes."""
    bytes_p_m = bits_per_sample // 8
    data_size = num_muestras * num_canales * bytes_p_m
    return struct.pack('<4sI4s4sIHHIIHH4sI',
        b'RIFF', 36 + data_size, b'WAVE', b'fmt ', 16, 1,
        num_canales, sample_rate, sample_rate * num_canales * bytes_p_m,
        num_canales * bytes_p_m, bits_per_sample, b'data', data_size)

def estereo2mono(ficEste, ficMono, canal=2):
    """Convierte de estéreo a mono según el canal especificado."""
    with open(ficEste, 'rb') as f_in, open(ficMono, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        if fmt['channels'] != 2: raise ValueError("El fichero de origen no es estéreo.")
        f_in.seek(pos)
        muestras = struct.unpack(f"<{size//2}h", f_in.read(size))
        L, R = muestras[0::2], muestras[1::2]
        if canal == 0: res = L
        elif canal == 1: res = R
        elif canal == 2: res = [(l + r) // 2 for l, r in zip(L, R)]
        elif canal == 3: res = [(l - r) // 2 for l, r in zip(L, R)]
        f_out.write(_crear_cabecera(1, fmt['rate'], 16, len(res)))
        f_out.write(struct.pack(f"<{len(res)}h", *res))

def mono2estereo(ficIzq, ficDer, ficEste):
    """Combina dos ficheros mono en uno estéreo."""
    with open(ficIzq, 'rb') as f_izq, open(ficDer, 'rb') as f_der, open(ficEste, 'wb') as f_out:
        fmt_l, pos_l, size_l = _leer_cabecera(f_izq)
        fmt_r, pos_r, size_r = _leer_cabecera(f_der)
        f_izq.seek(pos_l)
        f_der.seek(pos_r)
        L = struct.unpack(f"<{size_l//2}h", f_izq.read(size_l))
        R = struct.unpack(f"<{size_r//2}h", f_der.read(size_r))
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(_crear_cabecera(2, fmt_l['rate'], 16, len(L)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))

def codEstereo(ficEste, ficCod):
    """Codifica estéreo 16-bit en un contenedor de 32-bit (S | D)."""
    with open(ficEste, 'rb') as f_in, open(ficCod, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        f_in.seek(pos)
        muestras = struct.unpack(f"<{size//2}h", f_in.read(size))
        L, R = muestras[0::2], muestras[1::2]
        S = [(l + r) // 2 for l, r in zip(L, R)]
        D = [(l - r) // 2 for l, r in zip(L, R)]
        cod_32 = [((s & 0xFFFF) << 16) | (d & 0xFFFF) for s, d in zip(S, D)]
        f_out.write(_crear_cabecera(1, fmt['rate'], 32, len(cod_32)))
        f_out.write(struct.pack(f"<{len(cod_32)}I", *cod_32))

def decEstereo(ficCod, ficEste):
    """Decodifica el formato de 32-bit de vuelta a estéreo 16-bit."""
    with open(ficCod, 'rb') as f_in, open(ficEste, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        f_in.seek(pos)
        muestras_32 = struct.unpack(f"<{size//4}I", f_in.read(size))
        S_raw = [(m >> 16) & 0xFFFF for m in muestras_32]
        D_raw = [m & 0xFFFF for m in muestras_32]
        S = [s if s < 0x8000 else s - 0x10000 for s in S_raw]
        D = [d if d < 0x8000 else d - 0x10000 for d in D_raw]
        L = [s + d for s, d in zip(S, D)]
        R = [s - d for s, d in zip(S, D)]
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(_crear_cabecera(2, fmt['rate'], 16, len(S)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))
Comprobación del funcionamiento
Es responsabilidad del alumno comprobar que las distintas funciones realizan su cometido de manera correcta.
Para ello, se recomienda usar la canción suministrada al efecto.
De todos modos, recuerde que, aunque sea en alemán, se trata de los Beatles, así que procure no destrozar
innecesariamente la canción.  

Código desarrollado
Inserte a continuación el código de los métodos desarrollados en esta tarea, usando los comandos necesarios
para que se realice el realce sintáctico en Python del mismo.  

Código de estereo2mono()
Python
def estereo2mono(ficEste, ficMono, canal=2):
    with open(ficEste, 'rb') as f_in, open(ficMono, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        if fmt['channels'] != 2: raise ValueError("El fichero de origen no es estéreo.")
        f_in.seek(pos)
        muestras = struct.unpack(f"<{size//2}h", f_in.read(size))
        L, R = muestras[0::2], muestras[1::2]
        if canal == 0: res = L
        elif canal == 1: res = R
        elif canal == 2: res = [(l + r) // 2 for l, r in zip(L, R)]
        elif canal == 3: res = [(l - r) // 2 for l, r in zip(L, R)]
        f_out.write(_crear_cabecera(1, fmt['rate'], 16, len(res)))
        f_out.write(struct.pack(f"<{len(res)}h", *res))
Código de mono2estereo()
Python
def mono2estereo(ficIzq, ficDer, ficEste):
    with open(ficIzq, 'rb') as f_izq, open(ficDer, 'rb') as f_der, open(ficEste, 'wb') as f_out:
        fmt_l, pos_l, size_l = _leer_cabecera(f_izq)
        fmt_r, pos_r, size_r = _leer_cabecera(f_der)
        f_izq.seek(pos_l)
        f_der.seek(pos_r)
        L = struct.unpack(f"<{size_l//2}h", f_izq.read(size_l))
        R = struct.unpack(f"<{size_r//2}h", f_der.read(size_r))
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(_crear_cabecera(2, fmt_l['rate'], 16, len(L)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))
Código de codEstereo()
Python
def codEstereo(ficEste, ficCod):
    with open(ficEste, 'rb') as f_in, open(ficCod, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        f_in.seek(pos)
        muestras = struct.unpack(f"<{size//2}h", f_in.read(size))
        L, R = muestras[0::2], muestras[1::2]
        S = [(l + r) // 2 for l, r in zip(L, R)]
        D = [(l - r) // 2 for l, r in zip(L, R)]
        cod_32 = [((s & 0xFFFF) << 16) | (d & 0xFFFF) for s, d in zip(S, D)]
        f_out.write(_crear_cabecera(1, fmt['rate'], 32, len(cod_32)))
        f_out.write(struct.pack(f"<{len(cod_32)}I", *cod_32))
Código de decEstereo()
Python
def decEstereo(ficCod, ficEste):
    with open(ficCod, 'rb') as f_in, open(ficEste, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        f_in.seek(pos)
        muestras_32 = struct.unpack(f"<{size//4}I", f_in.read(size))
        S_raw = [(m >> 16) & 0xFFFF for m in muestras_32]
        D_raw = [m & 0xFFFF for m in muestras_32]
        S = [s if s < 0x8000 else s - 0x10000 for s in S_raw]
        D = [d if d < 0x8000 else d - 0x10000 for d in D_raw]
        L = [s + d for s, d in zip(S, D)]
        R = [s - d for s, d in zip(S, D)]
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(_crear_cabecera(2, fmt['rate'], 16, len(S)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))