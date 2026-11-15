# Carcasa de chapa inoxidable — ayModbusConverter MINI

Dos piezas de acero inoxidable AISI 304 de 1,0 mm, todos los dobleces a 90°, más dos
bases de riel DIN impresas en 3D.

![Desarrollos planos](desarrollos.png)

---

## 1. Concepto

| Pieza | Material | Dobleces | Desarrollo |
|---|---|:-:|---|
| 1 · Chasis en U | Inox 304, 1,0 mm | 2 | 78,0 × 140,3 mm |
| 2 · Tapa en U | Inox 304, 1,0 mm | 4 | 148,3 × 94,0 mm |
| 3 · Clip DIN ×2 | PETG o ABS | — | impreso |

Chapa bruta: **249 cm² por equipo**, unos **197 g** de inoxidable.

**Todas las aberturas van en el chasis.** La pared inferior lleva la ventana de la bornera
de 4 vías y la superior la del RJ45 del módulo, que sale por ahí porque el módulo va con
el eje largo vertical. El PCB se atornilla al fondo sobre cuatro separadores de 6 mm.

La **tapa** envuelve el frente y los dos laterales y lleva **dos agujeros**: Ø3,2 mm para
el LED de enlace y Ø4,5 mm para acceder al pulsador de configuración, más la rejilla de
ventilación del costado derecho. Se fija con cuatro tornillos M3 a través de dos pestañas.

| Abertura de la tapa | Ø | Z (a lo largo del riel) | Y (vertical) |
|---|:-:|:-:|:-:|
| LED de enlace Modbus | 3,2 mm | −25,00 mm | −21,27 mm |
| Pulsador CFG | 4,5 mm | −13,75 mm | −21,25 mm |

Las dos cotas salen de la posición real de D1 y S1 en el PCB: `gen_carcasa.py` importa
`gen_pcb.py` y las calcula, así que no pueden desincronizarse. Entre la cara del PCB y la
tapa hay **28,4 mm**, de modo que el LED necesita guía de luz (o patillas largas) y el
pulsador se acciona con la punta de un destornillador de 3 mm a través del agujero.

Las borneras quedan **retenidas por la chapa**: el cuerpo del conector asoma por la
ventana y la pared de 1 mm absorbe el esfuerzo del cable, en lugar de transmitirlo a las
soldaduras del PCB. Es la razón de que las ventanas sean ajustadas.

---

## 2. Cotas

| Concepto | Valor |
|---|---|
| Interior | 78 × 68 × 36 mm |
| Ventana de la bornera | 24 × 16 mm, a 6,0 mm del fondo |
| Ventana del RJ45 | 17 × 17,1 mm, a 15,1 mm del fondo |
| Tornillos de la tapa | ±28 mm del centro |
| Espesor | 1,0 mm |
| Radio interior de doblado | 1,0 mm |
| Factor K | 0,44 (inox recocido) |
| Bend allowance 90° | 2,262 mm |
| Deducción de doblado | 1,738 mm |
| Alivio de esquina | 2,0 mm |

Altura ocupada dentro de la caja: 6 mm de separador + 1,6 de PCB + 8,5 de zócalo + 1,6 del
PCB del módulo + 13,5 del jack = **31,2 mm** de los 36 disponibles. Quedan 4,8 mm.

La ventana del RJ45 ya no se acota a mano: se deriva de ese mismo apilado, de modo que si
cambias el zócalo o el separador, la ventana se mueve con ellos. Una comprobación verifica
que la ventana cubra el cuerpo del jack por arriba y por abajo.

Los tornillos de la tapa pasaron de ±24 a **±28 mm** del centro: a ±24 el taladro de la
pared superior caía dentro de la ventana del RJ45, y el de la inferior rozaba la de la
bornera. Además el chasis los tenía a ±24 y la pestaña de la tapa a ±25, 1 mm de
desalineación con agujeros de 3,2 para tornillos de 3. Ahora los dos salen de la misma
constante y hay una comprobación que lo contrasta.

> El factor K de 0,44 es el valor habitual del inoxidable recocido con radio igual al
> espesor. Si tu taller trabaja con otro, cámbialo en `gen_carcasa.py` y vuelve a generar
> los DXF: el desarrollo cambia unas décimas por doblez.

---

## 3. Archivos

| Archivo | Para qué sirve |
|---|---|
| `pieza1_chasis_desarrollo.dxf` | Corte láser y plegado del chasis |
| `pieza2_tapa_desarrollo.dxf` | Corte láser y plegado de la tapa |
| `desarrollos.png` | Vista rápida de ambos desarrollos |
| `fusion_carcasa.py` | Script de Fusion 360 que construye el 3D |
| `clip_din35.scad` | Clip de riel DIN paramétrico en OpenSCAD |
| `../tools/gen_carcasa.py` | Generador de los DXF (Python puro) |

### Capas de los DXF

| Capa | Color | Significado |
|---|---|---|
| `CORTE` | blanco | Contorno y ventanas: se cortan |
| `DOBLEZ` | rojo | Líneas de plegado: **no cortar** |
| `TEXTO` | verde | Anotaciones, se pueden borrar |

Avisa al taller de que las líneas rojas son de plegado. Es el malentendido más caro que
puede ocurrir con estos archivos.

---

## 4. Fusion 360

> **Los dos scripts de Fusion están en la geometría de la Rev D** (interior 104 × 82 × 40,
> PCB 95 × 72, dos borneras, RJ45 saliendo por la tapa). Los DXF, los PNG y este README sí
> están al día. Hasta que los reescriba y los verifique contra su informe en disco, el 3D
> que generan no coincide con la chapa. Las cotas de las secciones 6 y 7 vienen de ese
> modelo antiguo y quedan como referencia de la orientación, no de las medidas.

`fusion_carcasa.py` usa la API `adsk`, que **solo existe dentro de Fusion**. No se ejecuta
desde una terminal.

1. Fusion 360 → Utilidades → Complementos → Scripts y complementos
2. Crear → Script → Python, nombre `carcasa_aymc`
3. Sustituye el archivo generado por este y pulsa Ejecutar

Crea un documento con tres componentes: `Chasis`, `Tapa` y `ClipDIN`. Las piezas se
modelan como sólidos con el espesor y los radios correctos, porque la API de Fusion no
expone las operaciones de chapa. Para el patrón plano dentro de Fusion: selecciona una
cara → Chapa → Crear pieza de chapa → Crear patrón plano. Si solo vas a cortar, los DXF
de esta carpeta ya están listos y no hace falta Fusion.

Todos los parámetros están arriba del script, en milímetros.

---

## 5. Anclaje de riel DIN

Se usa el **adaptador DIN comercial verde** que ya está en uso, no una pieza impresa. Es
un cuerpo nervado con gancho fijo en un extremo y gancho de entrada en el otro, que
abraza el riel TS35 por debajo y ofrece arriba una cara plana con tres agujeros.

Se necesitan **dos unidades** por equipo, atornilladas al dorso del chasis y separadas
60 mm entre ejes. El clip va con su eje largo **en vertical**, perpendicular al riel.

### Patrón de taladros en el chasis

| Concepto | Valor |
|---|---|
| Agujeros por clip | 3 |
| Paso entre centros | 11,0 mm |
| Rosca | M2 |
| Taladro en la chapa | Ø 2,4 mm (paso libre) |
| Separación entre clips | 60 mm (±30 del centro) |

Los seis taladros ya están en `pieza1_chasis_desarrollo.dxf`. Tornillos M2 × 6 con tuerca
o, mejor, tuercas remachables M2 en la chapa para poder desmontar sin acceso por detrás.

### Cotas tomadas de la foto — confirmar con calibre

Estas salen de medir las fotos contra la cuadrícula de 5 mm y la regla, cruzadas con el
paso de 11 mm. Tienen un margen de error de alrededor del 10 %:

| Cota | Estimación | Para qué hace falta |
|---|---|---|
| Largo del clip | ≈ 38–44 mm | Holgura en el dorso |
| Ancho del clip | ≈ 9 mm | Holgura entre clips |
| Diámetro del agujero | ≈ 2,2 mm | Coherente con M2 |
| Alto total con ganchos | sin medir | Separación del riel al tablero |

Para el chasis basta con el patrón de taladros, que es dato firme. Las demás solo hacen
falta si en algún momento se quiere imprimir un repuesto del clip.

> `clip_din35.scad` queda como diseño alternativo imprimible, por si hiciera falta un
> repuesto. No pretende ser una copia del adaptador comercial.

---

## 6. Ensamble de orientación

`fusion_ensamble.py` monta en Fusion el riel DIN, los dos anclajes, el chasis, los
separadores, el PCB, el módulo, las borneras y la tornillería, cada uno en su sitio.
Sirve para fijar la orientación **antes** de rutear el PCB.

### Ejes

| Eje | Dirección |
|---|---|
| +X | profundidad, sale del tablero hacia el operador |
| +Y | vertical |
| +Z | a lo largo del riel |

### Posiciones verificadas sobre el modelo

| Pieza | X (mm) | Y (mm) | Z (mm) |
|---|---|---|---|
| Riel DIN TS35 | −12,5 … −5,0 | −17,5 … 17,5 | tramo libre |
| Anclaje DIN | −7,0 … −1,0 | −22,0 … 22,0 | ±30 ±4,5 |
| Chasis | −1,0 … 40,0 | −42,0 … 42,0 | −52,0 … 52,0 |
| PCB y componentes | −3,5 … 33,1 | −42,0 … 42,0 | −47,5 … 47,5 |
| Tornillos M2 del anclaje | −1,0 … 4,0 | −13,0 … 13,0 | −32,0 … 32,0 |

El script comprueba solo estos rangos y marca `OK` o `MAL` en el informe.

### Lo que fija el ensamble

- **El riel corre horizontal** y los anclajes van con su eje largo **vertical**, cruzándolo.
  Los tres agujeros M2 quedan en columna, a 11 mm.
- **Los tornillos M2 entran desde dentro de la caja** hacia el riel. Van antes que el PCB:
  una vez montada la placa no se llega a ellos. Si prefieres poder desmontar sin sacar el
  PCB, pon tuercas remachables M2 en la chapa y atornilla desde el anclaje.
- **J1 (24 VDC) sale por arriba y J2 (RS-485) por abajo.** El cuerpo de la bornera llega
  justo a la cara exterior de la pared, así que la chapa retiene el conector.
- **El RJ45 sale por la pared superior del chasis**, no por la tapa. El módulo se enchufa
  con los pines 13 y 14 arriba, que es el extremo del jack; sobresale 10 mm del borde del
  PCB y atraviesa la pared. Enchufado al revés, el jack caería sobre la bornera.
- **Los separadores del PCB quedan fuera de la banda del riel**: están a ±32 mm en vertical
  y el riel solo ocupa ±17,5, así que las tuercas del dorso no tocan el riel.

### Cotas que salen de aquí

| Concepto | Valor |
|---|---|
| Saliente total desde el fondo del riel | 52,5 mm |
| Altura ocupada dentro de la caja | 31,2 de 36,0 mm |
| Holgura libre delante del módulo | 4,8 mm |

> `CLIP_BASE`, `CLIP_L` y `CLIP_WD` son estimaciones de foto. En cuanto midas el anclaje
> real con calibre, corrígelas arriba del script: el saliente total y la posición del riel
> dependen directamente de ellas.

---

## 7. Antes de mandar a cortar

Cuatro cosas que conviene verificar contra el material real, porque salen de cotas
nominales y no de piezas medidas:

1. **Ventana del RJ45**: 17 × 17,1 mm en la pared superior, a 15,1 mm del fondo. Mide el
   jack de tu módulo antes de cortar; la holgura es de poco más de 1 mm. El alto sale de
   suponer 13,5 mm de cuerpo del jack sobre el PCB del módulo.
2. **Ventana de la bornera**: 24 × 16 mm en la pared inferior, a 6 mm del fondo. Depende
   del fabricante del conector de 5,08.
3. **Aberturas de la tapa**: LED Ø3,2 a Z = −25,0 / Y = −21,3; pulsador Ø4,5 a
   Z = −13,8 / Y = −21,3, ambos respecto al centro de la tapa.
4. **Holgura en profundidad**: quedan 4,8 mm entre el jack y la tapa. Si usas zócalos
   torneados más altos, sube `D_INT`.

Lo barato es cortar una pieza de prueba en acero al carbono o incluso en cartón de 1 mm
antes de lanzar la tirada en inoxidable.

---

## 8. Montaje

1. Atornilla los dos clips DIN al dorso del chasis (M3 × 8, avellanados).
2. Monta los cuatro separadores M3 de 6 mm en el fondo.
3. Coloca el PCB ya poblado, con las borneras asomando por las ventanas.
4. Enchufa la WT32-ETH01 en los zócalos, **con el RJ45 hacia la ventana de arriba**.
5. Monta la guía de luz del LED (o dobla las patillas de D1 hasta la altura de la tapa).
6. Desliza la tapa y fíjala con los cuatro M3 × 6, comprobando que el LED cae en su
   agujero y el pulsador bajo el suyo.
7. Engancha el equipo al riel: primero el lado del gancho rígido, luego presiona el otro.

Para desmontar, haz palanca suave en el brazo flexible con un destornillador plano.
