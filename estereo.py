
"""
Nombre y apellidos: Pedro Muñoz Álvarez
Descripción: Módulo para el manejo de canales estéreo y codificación
             semisuma/semidiferencia en ficheros WAVE.
"""

import struct

def leer_cabecera(f):
    """Lee la cabecera WAVE de 44 bytes."""
    f.seek(0)
    datos = struct.unpack('<4sI4s4sIHHIIHH4sI', f.read(44))
    return {'rate': datos[7], 'bits': datos[10], 'size': datos[12]}

def crear_cabecera(num_canales, sample_rate, bits_per_sample, num_muestras):
    """Crea una cabecera WAVE de 44 bytes."""
    bytes_p_m = bits_per_sample // 8
    s2size = num_muestras * num_canales * bytes_p_m
    return struct.pack('<4sI4s4sIHHIIHH4sI',
        b'RIFF', 36 + s2size, b'WAVE', b'fmt ', 16, 1,
        num_canales, sample_rate, sample_rate * num_canales * bytes_p_m,
        num_canales * bytes_p_m, bits_per_sample, b'data', s2size)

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

def mono2estereo(ficIzq, ficDer, ficEste):
    """Junta dos mono en un estéreo."""
    with open(ficIzq, 'rb') as f_izq, open(ficDer, 'rb') as f_der, open(ficEste, 'wb') as f_out:
        h = leer_cabecera(f_izq)
        L = struct.unpack(f"<{h['size']//2}h", f_izq.read())
        R = struct.unpack(f"<{leer_cabecera(f_der)['size']//2}h", f_der.read())
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(crear_cabecera(2, h['rate'], 16, len(L)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))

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
        
        # EL TRUCO: Forzamos a que el número se interprete como entero de 32 bits con signo ('i')
        # usando struct para la conversión individual si es necesario o empaquetando como 'I' (unsigned)
        f_out.write(crear_cabecera(1, h['rate'], 32, len(cod_raw)))
        f_out.write(struct.pack(f"<{len(cod_raw)}I", *cod_raw)) # Usamos 'I' mayúscula para evitar el error de rango

def decEstereo(ficCod, ficEste):
    """Decodifica de 32 bits a estéreo de 16 bits."""
    with open(ficCod, 'rb') as f_in, open(ficEste, 'wb') as f_out:
        h = leer_cabecera(f_in)
        # Leemos como 'I' (unsigned) para que coincida con cómo lo guardamos
        muestras_32 = struct.unpack(f"<{h['size']//4}I", f_in.read())
        
        # Extraemos S y D y recuperamos el signo de 16 bits usando 'h'
        S = [struct.unpack('<h', struct.pack('<H', (m >> 16) & 0xFFFF))[0] for m in muestras_32]
        D = [struct.unpack('<h', struct.pack('<H', m & 0xFFFF))[0] for m in muestras_32]
        
        L = [s + d for s, d in zip(S, D)]
        R = [s - d for s, d in zip(S, D)]
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(crear_cabecera(2, h['rate'], 16, len(S)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))

        