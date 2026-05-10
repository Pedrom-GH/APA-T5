# Sonido estéreo y ficheros WAVE

## Nom i cognoms

> [!Important]
> Introduzca a continuación su nombre y apellidos:
>
> Pedro Muñoz


### Entrega

#### Fichero `estereo.py`

``` python
"""
Nom: Biel Batet Tudela

Pràctica: Sonido estéreo y ficheros WAVE

Descripció:
Aquest fitxer conté funcions per manipular fitxers WAVE PCM:
- convertir una senyal estèreo a mono
- crear una senyal estèreo a partir de dos fitxers mono
- codificar una senyal estèreo en una senyal mono de 32 bits
- descodificar una senyal mono de 32 bits a estèreo
"""

import struct


def _leer_cabecera(f):
    if f.read(4) != b"RIFF":
        raise ValueError("No es un fichero RIFF")

    f.read(4)

    if f.read(4) != b"WAVE":
        raise ValueError("No es un fichero WAVE")

    fmt = None
    data_pos = None
    data_size = None

    while True:
        chunk_id = f.read(4)

        if len(chunk_id) < 4:
            break

        chunk_size = struct.unpack("<I", f.read(4))[0]

        if chunk_id == b"fmt ":
            contenido = f.read(chunk_size)

            datos_fmt = struct.unpack("<HHIIHH", contenido[:16])

            fmt = {
                "audio_format": datos_fmt[0],
                "num_channels": datos_fmt[1],
                "sample_rate": datos_fmt[2],
                "byte_rate": datos_fmt[3],
                "block_align": datos_fmt[4],
                "bits_per_sample": datos_fmt[5],
            }

        elif chunk_id == b"data":
            data_pos = f.tell()
            data_size = chunk_size
            f.seek(chunk_size, 1)

        else:
            f.seek(chunk_size, 1)

        if chunk_size % 2 == 1:
            f.seek(1, 1)

    if fmt is None:
        raise ValueError("No se ha encontrado el bloque fmt")

    if data_pos is None:
        raise ValueError("No se ha encontrado el bloque data")

    if fmt["audio_format"] != 1:
        raise ValueError("El fichero no es PCM lineal")

    return fmt, data_pos, data_size


def _escribir_cabecera(f, num_channels, sample_rate, bits_per_sample,
                       num_samples):
    bytes_per_sample = bits_per_sample // 8
    block_align = num_channels * bytes_per_sample
    byte_rate = sample_rate * block_align
    data_size = num_samples * block_align
    riff_size = 36 + data_size

    f.write(b"RIFF")
    f.write(struct.pack("<I", riff_size))
    f.write(b"WAVE")

    f.write(b"fmt ")
    f.write(struct.pack("<I", 16))
    f.write(struct.pack("<H", 1))
    f.write(struct.pack("<H", num_channels))
    f.write(struct.pack("<I", sample_rate))
    f.write(struct.pack("<I", byte_rate))
    f.write(struct.pack("<H", block_align))
    f.write(struct.pack("<H", bits_per_sample))

    f.write(b"data")
    f.write(struct.pack("<I", data_size))


def _limitar_16(x):
    if x > 32767:
        return 32767
    if x < -32768:
        return -32768
    return int(x)


def _a_signed_16(x):
    x = x & 0xFFFF

    if x >= 0x8000:
        x -= 0x10000

    return x


def estereo2mono(ficEste, ficMono, canal=2):
    with open(ficEste, "rb") as entrada:
        fmt, data_pos, data_size = _leer_cabecera(entrada)

        if fmt["num_channels"] != 2:
            raise ValueError("El fichero de entrada debe ser estéreo")

        if fmt["bits_per_sample"] != 16:
            raise ValueError("El fichero debe tener muestras de 16 bits")

        num_muestras = data_size // 4

        with open(ficMono, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=1,
                sample_rate=fmt["sample_rate"],
                bits_per_sample=16,
                num_samples=num_muestras
            )

            entrada.seek(data_pos)

            for _ in range(num_muestras):
                izq = struct.unpack("<h", entrada.read(2))[0]
                der = struct.unpack("<h", entrada.read(2))[0]

                if canal == 0:
                    valor = izq
                elif canal == 1:
                    valor = der
                elif canal == 2:
                    valor = (izq + der) // 2
                elif canal == 3:
                    valor = (izq - der) // 2
                else:
                    raise ValueError("El canal debe ser 0, 1, 2 o 3")

                salida.write(struct.pack("<h", _limitar_16(valor)))


def mono2estereo(ficIzq, ficDer, ficEste):
    with open(ficIzq, "rb") as izq, open(ficDer, "rb") as der:
        fmt_i, data_pos_i, data_size_i = _leer_cabecera(izq)
        fmt_d, data_pos_d, data_size_d = _leer_cabecera(der)

        if fmt_i["num_channels"] != 1 or fmt_d["num_channels"] != 1:
            raise ValueError("Los dos ficheros deben ser mono")

        if fmt_i["bits_per_sample"] != 16 or fmt_d["bits_per_sample"] != 16:
            raise ValueError("Los dos ficheros deben ser de 16 bits")

        if fmt_i["sample_rate"] != fmt_d["sample_rate"]:
            raise ValueError("Deben tener la misma frecuencia de muestreo")

        num_muestras_i = data_size_i // 2
        num_muestras_d = data_size_d // 2

        if num_muestras_i != num_muestras_d:
            raise ValueError("Deben tener el mismo número de muestras")

        with open(ficEste, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=2,
                sample_rate=fmt_i["sample_rate"],
                bits_per_sample=16,
                num_samples=num_muestras_i
            )

            izq.seek(data_pos_i)
            der.seek(data_pos_d)

            for _ in range(num_muestras_i):
                valor_izq = struct.unpack("<h", izq.read(2))[0]
                valor_der = struct.unpack("<h", der.read(2))[0]

                salida.write(struct.pack("<h", valor_izq))
                salida.write(struct.pack("<h", valor_der))


def codEstereo(ficEste, ficCod):
    with open(ficEste, "rb") as entrada:
        fmt, data_pos, data_size = _leer_cabecera(entrada)

        if fmt["num_channels"] != 2:
            raise ValueError("El fichero de entrada debe ser estéreo")

        if fmt["bits_per_sample"] != 16:
            raise ValueError("El fichero debe tener muestras de 16 bits")

        num_muestras = data_size // 4

        with open(ficCod, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=1,
                sample_rate=fmt["sample_rate"],
                bits_per_sample=32,
                num_samples=num_muestras
            )

            entrada.seek(data_pos)

            for _ in range(num_muestras):
                izq = struct.unpack("<h", entrada.read(2))[0]
                der = struct.unpack("<h", entrada.read(2))[0]

                semisuma = _limitar_16((izq + der) // 2)
                semidiferencia = _limitar_16((izq - der) // 2)

                valor32 = (semisuma << 16) | (semidiferencia & 0xFFFF)

                salida.write(struct.pack("<i", valor32))


def decEstereo(ficCod, ficEste):
    with open(ficCod, "rb") as entrada:
        fmt, data_pos, data_size = _leer_cabecera(entrada)

        if fmt["num_channels"] != 1:
            raise ValueError("El fichero codificado debe ser mono")

        if fmt["bits_per_sample"] != 32:
            raise ValueError("El fichero codificado debe tener muestras de 32 bits")

        num_muestras = data_size // 4

        with open(ficEste, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=2,
                sample_rate=fmt["sample_rate"],
                bits_per_sample=16,
                num_samples=num_muestras
            )

            entrada.seek(data_pos)

            for _ in range(num_muestras):
                valor32 = struct.unpack("<i", entrada.read(4))[0]

                semisuma = valor32 >> 16
                semidiferencia = _a_signed_16(valor32)

                izq = _limitar_16(semisuma + semidiferencia)
                der = _limitar_16(semisuma - semidiferencia)

                salida.write(struct.pack("<h", izq))
                salida.write(struct.pack("<h", der))

```

#### Comprobación del funcionamiento

Es responsabilidad del alumno comprobar que las distintas funciones realizan su cometido de manera correcta.
Para ello, se recomienda usar la canción [Komm, gib mir deine Hand](wav/komm.wav), suminstrada al efecto.
De todos modos, recuerde que, aunque sea en alemán, se trata de los Beatles, así que procure no destrozar
innecesariamente la canción.

#### Código desarrollado

Inserte a continuación el código de los métodos desarrollados en esta tarea, usando los comandos necesarios
para que se realice el realce sintáctico en Python del mismo (no vale insertar una imagen o una captura de
pantalla, debe hacerse en formato *markdown*).

##### Código de `estereo2mono()`

```python
def estereo2mono(ficEste, ficMono, canal=2):
    with open(ficEste, "rb") as entrada:
        fmt, data_pos, data_size = _leer_cabecera(entrada)

        if fmt["num_channels"] != 2:
            raise ValueError("El fichero de entrada debe ser estéreo")

        if fmt["bits_per_sample"] != 16:
            raise ValueError("El fichero debe tener muestras de 16 bits")

        num_muestras = data_size // 4

        with open(ficMono, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=1,
                sample_rate=fmt["sample_rate"],
                bits_per_sample=16,
                num_samples=num_muestras
            )

            entrada.seek(data_pos)

            for _ in range(num_muestras):
                izq = struct.unpack("<h", entrada.read(2))[0]
                der = struct.unpack("<h", entrada.read(2))[0]

                if canal == 0:
                    valor = izq
                elif canal == 1:
                    valor = der
                elif canal == 2:
                    valor = (izq + der) // 2
                elif canal == 3:
                    valor = (izq - der) // 2
                else:
                    raise ValueError("El canal debe ser 0, 1, 2 o 3")

                salida.write(struct.pack("<h", _limitar_16(valor)))
```

##### Código de `mono2estereo()`

```python
def mono2estereo(ficIzq, ficDer, ficEste):
    with open(ficIzq, "rb") as izq, open(ficDer, "rb") as der:
        fmt_i, data_pos_i, data_size_i = _leer_cabecera(izq)
        fmt_d, data_pos_d, data_size_d = _leer_cabecera(der)

        if fmt_i["num_channels"] != 1 or fmt_d["num_channels"] != 1:
            raise ValueError("Los dos ficheros deben ser mono")

        if fmt_i["bits_per_sample"] != 16 or fmt_d["bits_per_sample"] != 16:
            raise ValueError("Los dos ficheros deben ser de 16 bits")

        if fmt_i["sample_rate"] != fmt_d["sample_rate"]:
            raise ValueError("Deben tener la misma frecuencia de muestreo")

        num_muestras_i = data_size_i // 2
        num_muestras_d = data_size_d // 2

        if num_muestras_i != num_muestras_d:
            raise ValueError("Deben tener el mismo número de muestras")

        with open(ficEste, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=2,
                sample_rate=fmt_i["sample_rate"],
                bits_per_sample=16,
                num_samples=num_muestras_i
            )

            izq.seek(data_pos_i)
            der.seek(data_pos_d)

            for _ in range(num_muestras_i):
                valor_izq = struct.unpack("<h", izq.read(2))[0]
                valor_der = struct.unpack("<h", der.read(2))[0]

                salida.write(struct.pack("<h", valor_izq))
                salida.write(struct.pack("<h", valor_der))
```

##### Código de `codEstereo()`

```python
def codEstereo(ficEste, ficCod):
    with open(ficEste, "rb") as entrada:
        fmt, data_pos, data_size = _leer_cabecera(entrada)

        if fmt["num_channels"] != 2:
            raise ValueError("El fichero de entrada debe ser estéreo")

        if fmt["bits_per_sample"] != 16:
            raise ValueError("El fichero debe tener muestras de 16 bits")

        num_muestras = data_size // 4

        with open(ficCod, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=1,
                sample_rate=fmt["sample_rate"],
                bits_per_sample=32,
                num_samples=num_muestras
            )

            entrada.seek(data_pos)

            for _ in range(num_muestras):
                izq = struct.unpack("<h", entrada.read(2))[0]
                der = struct.unpack("<h", entrada.read(2))[0]

                semisuma = _limitar_16((izq + der) // 2)
                semidiferencia = _limitar_16((izq - der) // 2)

                valor32 = (semisuma << 16) | (semidiferencia & 0xFFFF)

                salida.write(struct.pack("<i", valor32))
```

##### Código de `decEstereo()`

```python
def decEstereo(ficCod, ficEste):
    with open(ficCod, "rb") as entrada:
        fmt, data_pos, data_size = _leer_cabecera(entrada)

        if fmt["num_channels"] != 1:
            raise ValueError("El fichero codificado debe ser mono")

        if fmt["bits_per_sample"] != 32:
            raise ValueError("El fichero codificado debe tener muestras de 32 bits")

        num_muestras = data_size // 4

        with open(ficEste, "wb") as salida:
            _escribir_cabecera(
                salida,
                num_channels=2,
                sample_rate=fmt["sample_rate"],
                bits_per_sample=16,
                num_samples=num_muestras
            )

            entrada.seek(data_pos)

            for _ in range(num_muestras):
                valor32 = struct.unpack("<i", entrada.read(4))[0]

                semisuma = valor32 >> 16
                semidiferencia = _a_signed_16(valor32)

                izq = _limitar_16(semisuma + semidiferencia)
                der = _limitar_16(semisuma - semidiferencia)

                salida.write(struct.pack("<h", izq))
                salida.write(struct.pack("<h", der))
```
