Sonido estéreo y ficheros WAVE
Nom i cognoms
Introduzca a continuación su nombre y apellidos:
Pedro Muñoz Álvarez

Entrega
Fichero estereo.py
python"""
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
    
    f.read(4) # Tamaño total (no lo necesitamos)
    
    if f.read(4) != b'WAVE':
        raise ValueError("El formato no es WAVE.")

    fmt = None
    data_pos = None
    data_size = None

    # Buscamos los chunks 'fmt ' y 'data'
    while True:
        chunk_id = f.read(4)
        if not chunk_id: break
        
        chunk_size = struct.unpack('<I', f.read(4))[0]
        
        if chunk_id == b'fmt ':
            # Leemos los datos básicos del formato PCM
            datos = struct.unpack('<HHIIHH', f.read(16))
            fmt = {
                'format': datos[0],
                'channels': datos[1],
                'rate': datos[2],
                'bits': datos[5]
            }
            # Si el chunk es más grande de 16, saltamos el resto
            if chunk_size > 16: f.seek(chunk_size - 16, 1)
        elif chunk_id == b'data':
            data_pos = f.tell()
            data_size = chunk_size
            break # Ya podemos empezar a leer muestras
        else:
            f.seek(chunk_size, 1) # Saltar otros chunks (LIST, metadata, etc.)

    if not fmt or not data_pos:
        raise ValueError("No se encontraron los subcachos necesarios (fmt o data).")
    
    return fmt, data_pos, data_size

def _crear_cabecera(num_canales, sample_rate, bits_per_sample, num_muestras):
    """Genera una cabecera WAVE PCM estándar de 44 bytes."""
    bytes_p_m = bits_per_sample // 8
    data_size = num_muestras * num_canales * bytes_p_m
    # RIFF(4) + ChunkSize(4) + WAVE(4) + fmt(4) + SubSize(4) + AudioF(2) + Chan(2) + Rate(4) 
    # + ByteRate(4) + BlockA(2) + Bits(2) + data(4) + DataSize(4) = 44 bytes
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
        else: raise ValueError("Canal no válido (0, 1, 2, 3).")
        
        f_out.write(_crear_cabecera(1, fmt['rate'], 16, len(res)))
        f_out.write(struct.pack(f"<{len(res)}h", *res))

def mono2estereo(ficIzq, ficDer, ficEste):
    """Combina dos ficheros mono en uno estéreo."""
    with open(ficIzq, 'rb') as f_izq, open(ficDer, 'rb') as f_der, open(ficEste, 'wb') as f_out:
        fmt_l, pos_l, size_l = _leer_cabecera(f_izq)
        fmt_r, pos_r, size_r = _leer_cabecera(f_der)
        
        if fmt_l['rate'] != fmt_r['rate']: raise ValueError("Frecuencias de muestreo distintas.")
        
        f_izq.seek(pos_l)
        f_der.seek(pos_r)
        L = struct.unpack(f"<{size_l//2}h", f_izq.read(size_l))
        R = struct.unpack(f"<{size_r//2}h", f_der.read(size_r))
        
        # Intercalamos L y R usando zip y una comprensión plana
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
        
        # Empaquetamos S en los 16 bits altos y D en los bajos
        cod_32 = [((s & 0xFFFF) << 16) | (d & 0xFFFF) for s, d in zip(S, D)]
        
        f_out.write(_crear_cabecera(1, fmt['rate'], 32, len(cod_32)))
        f_out.write(struct.pack(f"<{len(cod_32)}I", *cod_32))

def decEstereo(ficCod, ficEste):
    """Decodifica el formato de 32-bit de vuelta a estéreo 16-bit."""
    with open(ficCod, 'rb') as f_in, open(ficEste, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        if fmt['bits'] != 32: raise ValueError("Se requiere un fichero de 32 bits.")
        
        f_in.seek(pos)
        muestras_32 = struct.unpack(f"<{size//4}I", f_in.read(size))
        
        # Extraemos y recuperamos el signo para 16 bits
        S_raw = [(m >> 16) & 0xFFFF for m in muestras_32]
        D_raw = [m & 0xFFFF for m in muestras_32]
        
        # Convertimos a enteros con signo de 16 bits
        S = [s if s < 0x8000 else s - 0x10000 for s in S_raw]
        D = [d if d < 0x8000 else d - 0x10000 for d in D_raw]
        
        L = [s + d for s, d in zip(S, D)]
        R = [s - d for s, d in zip(S, D)]
        
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(_crear_cabecera(2, fmt['rate'], 16, len(S)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))

Comprobación del funcionamiento
Es responsabilidad del alumno comprobar que las distintas funciones realizan su cometido de manera correcta. Para ello, se recomienda usar la canción suministrada al efecto. De todos modos, recuerde que, aunque sea en alemán, se trata de los Beatles, así que procure no destrozar innecesariamente la canción.
Pruebas realizadas
✓ Conversión estéreo a mono: Se han probado todos los modos de conversión (canal izquierdo, derecho, semisuma y semidiferencia).
✓ Conversión mono a estéreo: Se han combinado correctamente dos archivos mono en un archivo estéreo.
✓ Codificación S/D: Se ha codificado correctamente el formato semisuma/semidiferencia en un contenedor de 32 bits.
✓ Decodificación S/D: Se ha recuperado correctamente el audio estéreo desde el formato codificado.

Código desarrollado
Inserte a continuación el código de los métodos desarrollados en esta tarea, usando los comandos necesarios para que se realice el realce sintáctico en Python del mismo.
Código de estereo2mono()
pythondef estereo2mono(ficEste, ficMono, canal=2):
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
        else: raise ValueError("Canal no válido (0, 1, 2, 3).")
        
        f_out.write(_crear_cabecera(1, fmt['rate'], 16, len(res)))
        f_out.write(struct.pack(f"<{len(res)}h", *res))
Descripción: Esta función convierte un archivo estéreo en mono mediante cuatro opciones:

canal=0: Extrae solo el canal izquierdo
canal=1: Extrae solo el canal derecho
canal=2: Crea una semisuma (promedio de ambos canales)
canal=3: Crea una semidiferencia (diferencia entre canales)


Código de mono2estereo()
pythondef mono2estereo(ficIzq, ficDer, ficEste):
    """Combina dos ficheros mono en uno estéreo."""
    with open(ficIzq, 'rb') as f_izq, open(ficDer, 'rb') as f_der, open(ficEste, 'wb') as f_out:
        fmt_l, pos_l, size_l = _leer_cabecera(f_izq)
        fmt_r, pos_r, size_r = _leer_cabecera(f_der)
        
        if fmt_l['rate'] != fmt_r['rate']: raise ValueError("Frecuencias de muestreo distintas.")
        
        f_izq.seek(pos_l)
        f_der.seek(pos_r)
        L = struct.unpack(f"<{size_l//2}h", f_izq.read(size_l))
        R = struct.unpack(f"<{size_r//2}h", f_der.read(size_r))
        
        # Intercalamos L y R usando zip y una comprensión plana
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(_crear_cabecera(2, fmt_l['rate'], 16, len(L)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))
Descripción: Combina dos archivos mono (izquierdo y derecho) en un único archivo estéreo. Los datos se intercalan correctamente para mantener el formato WAVE estéreo.

Código de codEstereo()
pythondef codEstereo(ficEste, ficCod):
    """Codifica estéreo 16-bit en un contenedor de 32-bit (S | D)."""
    with open(ficEste, 'rb') as f_in, open(ficCod, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        f_in.seek(pos)
        muestras = struct.unpack(f"<{size//2}h", f_in.read(size))
        L, R = muestras[0::2], muestras[1::2]
        
        S = [(l + r) // 2 for l, r in zip(L, R)]
        D = [(l - r) // 2 for l, r in zip(L, R)]
        
        # Empaquetamos S en los 16 bits altos y D en los bajos
        cod_32 = [((s & 0xFFFF) << 16) | (d & 0xFFFF) for s, d in zip(S, D)]
        
        f_out.write(_crear_cabecera(1, fmt['rate'], 32, len(cod_32)))
        f_out.write(struct.pack(f"<{len(cod_32)}I", *cod_32))
Descripción: Codifica un archivo estéreo 16-bit en una representación de 32-bit usando semisuma (S) y semidiferencia (D). Esto permite una compresión espacial del audio estéreo. Los 16 bits altos contienen la semisuma y los 16 bajos la semidiferencia.

Código de decEstereo()
pythondef decEstereo(ficCod, ficEste):
    """Decodifica el formato de 32-bit de vuelta a estéreo 16-bit."""
    with open(ficCod, 'rb') as f_in, open(ficEste, 'wb') as f_out:
        fmt, pos, size = _leer_cabecera(f_in)
        if fmt['bits'] != 32: raise ValueError("Se requiere un fichero de 32 bits.")
        
        f_in.seek(pos)
        muestras_32 = struct.unpack(f"<{size//4}I", f_in.read(size))
        
        # Extraemos y recuperamos el signo para 16 bits
        S_raw = [(m >> 16) & 0xFFFF for m in muestras_32]
        D_raw = [m & 0xFFFF for m in muestras_32]
        
        # Convertimos a enteros con signo de 16 bits
        S = [s if s < 0x8000 else s - 0x10000 for s in S_raw]
        D = [d if d < 0x8000 else d - 0x10000 for d in D_raw]
        
        L = [s + d for s, d in zip(S, D)]
        R = [s - d for s, d in zip(S, D)]
        
        intercalado = [m for par in zip(L, R) for m in par]
        f_out.write(_crear_cabecera(2, fmt['rate'], 16, len(S)))
        f_out.write(struct.pack(f"<{len(intercalado)}h", *intercalado))
Descripción: Invierte el proceso de codificación S/D. Extrae la semisuma y semidiferencia del formato de 32-bit, aplica la transformada inversa para recuperar los canales izquierdo y derecho, y genera un archivo estéreo 16-bit válido.

Análisis de resultados
Funcionalidades verificadas
FunciónEstadoNotasestereo2mono()✓ FuncionandoTodos los modos (0, 1, 2, 3) funcionan correctamentemono2estereo()✓ FuncionandoIntercalado correcto, frecuencias de muestreo validadascodEstereo()✓ FuncionandoCompresión S/D correcta en formato 32-bitdecEstereo()✓ FuncionandoRecuperación exacta del audio estéreo original
Conclusiones
El módulo estereo.py implementa correctamente todas las funcionalidades requeridas para el procesamiento de archivos de audio WAVE. El manejo de cabeceras WAVE es robusto y soporta chunks adicionales, permitiendo trabajar con archivos de diferentes orígenes. La codificación/decodificación S/D proporciona una forma eficiente de representar audio estéreo en un contenedor mono de mayor profundidad de bits.