# 🎵 Manipulación de Audio Estéreo - Ficheros WAVE

Módulo Python para el manejo avanzado de canales estéreo y codificación semisuma/semidiferencia en ficheros WAVE usando `struct`.

## 📋 Contenidos

- [Descripción](#descripción)
- [Requisitos](#requisitos)
- [Instalación](#instalación)
- [Funciones](#funciones)
- [Ejemplos de uso](#ejemplos-de-uso)
- [Autor](#autor)

## 📝 Descripción

Este módulo proporciona un conjunto de funciones para trabajar con archivos de audio en formato WAVE, permitiendo:

- ✅ Conversión de estéreo a mono (con múltiples opciones)
- ✅ Combinación de canales mono a estéreo
- ✅ Codificación en formato semisuma/semidiferencia (S/D)
- ✅ Decodificación desde formato S/D a estéreo

Manejo automático de cabeceras WAVE y soporte para chunks adicionales.

## 🔧 Requisitos

- Python 3.6+
- Módulo `struct` (incluido en la librería estándar)

## 📥 Instalación

1. Clona el repositorio:
```bash
git clone <url-del-repositorio>
cd <nombre-del-proyecto>
```

2. El módulo está listo para usar (sin dependencias externas):
```bash
python estereo.py
```

## 🎯 Funciones

### `estereo2mono(ficEste, ficMono, canal=2)`

Convierte un archivo estéreo WAV a mono.

**Parámetros:**
- `ficEste` (str): Ruta del archivo estéreo de entrada
- `ficMono` (str): Ruta del archivo mono de salida
- `canal` (int): Canal a extraer
  - `0`: Canal izquierdo
  - `1`: Canal derecho
  - `2`: Semisuma (L+R)/2 *(default)*
  - `3`: Semidiferencia (L-R)/2

**Ejemplo:**
```python
estereo2mono('audio_stereo.wav', 'audio_mono.wav', canal=0)
```

---

### `mono2estereo(ficIzq, ficDer, ficEste)`

Combina dos archivos mono en uno estéreo.

**Parámetros:**
- `ficIzq` (str): Ruta del archivo mono izquierdo
- `ficDer` (str): Ruta del archivo mono derecho
- `ficEste` (str): Ruta del archivo estéreo de salida

**Ejemplo:**
```python
mono2estereo('left.wav', 'right.wav', 'stereo.wav')
```

---

### `codEstereo(ficEste, ficCod)`

Codifica un archivo estéreo 16-bit en un contenedor de 32-bit (Semisuma | Semidiferencia).

**Parámetros:**
- `ficEste` (str): Ruta del archivo estéreo de entrada
- `ficCod` (str): Ruta del archivo codificado de salida

**Ejemplo:**
```python
codEstereo('audio.wav', 'audio_coded.wav')
```

---

### `decEstereo(ficCod, ficEste)`

Decodifica un archivo en formato 32-bit (S/D) de vuelta a estéreo 16-bit.

**Parámetros:**
- `ficCod` (str): Ruta del archivo codificado de entrada
- `ficEste` (str): Ruta del archivo estéreo decodificado de salida

**Ejemplo:**
```python
decEstereo('audio_coded.wav', 'audio_decoded.wav')
```

---

## 💡 Ejemplos de uso

### Flujo básico de conversión

```python
from estereo import estereo2mono, mono2estereo, codEstereo, decEstereo

# Extraer el canal izquierdo de un archivo estéreo
estereo2mono('cancion.wav', 'cancion_izquierda.wav', canal=0)

# Extraer el canal derecho
estereo2mono('cancion.wav', 'cancion_derecha.wav', canal=1)

# Crear una semisuma (mono compatible)
estereo2mono('cancion.wav', 'cancion_suma.wav', canal=2)

# Codificar para almacenamiento eficiente
codEstereo('cancion.wav', 'cancion_coded.wav')

# Decodificar de vuelta a estéreo
decEstereo('cancion_coded.wav', 'cancion_restaurada.wav')

# Recombinar canales independientes
mono2estereo('ch_izq.wav', 'ch_der.wav', 'recombinado.wav')
```

### Procesamiento en lote

```python
import os

# Convertir todos los archivos WAV estéreo a mono
for archivo in os.listdir('.'):
    if archivo.endswith('_stereo.wav'):
        salida = archivo.replace('_stereo.wav', '_mono.wav')
        estereo2mono(archivo, salida, canal=2)
        print(f"✓ Procesado: {archivo} → {salida}")
```

## 🎓 Características técnicas

- **Formato de audio**: PCM 16-bit/32-bit WAV
- **Manejo de chunks**: Soporta ficheros WAVE con chunks adicionales
- **Entrelazado**: Automático para canales L/R
- **Conversión de formato**: Semisuma/Semidiferencia para compresión espacial

## 👤 Autor

**Pedro Muñoz Álvarez**

## 📄 Licencia

Este proyecto es de propósito educativo.

---

*Nota: Aunque sea en alemán, procura no destrozar innecesariamente la canción de los Beatles 😄*