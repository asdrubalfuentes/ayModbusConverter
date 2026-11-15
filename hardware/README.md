# PCB base — ayModbusConverter MINI

Rev F · KiCad 8 · **70 × 58 mm**, dos capas

Placa reducida al mínimo práctico, atornillada al chasis, que a su vez va al riel DIN por
los anclajes. La WT32-ETH01 se enchufa en dos zócalos de 13 pines con el **eje largo
vertical**: el RJ45 sale por la pared superior del chasis y la bornera por la inferior. La
tapa lleva el agujero del LED de enlace y el del pulsador de configuración.

![Trazado](pcb_preview.png)

---

## 1. Qué lleva

| Ref | Valor | Función |
|---|---|---|
| J1 | Bornera 4 vías, paso 5,08 | A, B, +V (9–24 VDC), GND |
| J2, J3 | Zócalo hembra 1×13, paso 2,54 | WT32-ETH01, filas a **22,86 mm** |
| U1 | 7805 TO-220 | +V → 5 V |
| U2 | MAX485 DIP-8 | Transceptor RS-485 half duplex |
| C1 | 100 µF / 25 V | Salida del regulador |
| C2 | 0,33 µF | Entrada del regulador |
| C3 | 100 nF | Desacoplo del MAX485 |
| R1 | 120 Ω | Terminación entre A y B |
| R2, R3 | 1 k / 2 k | Divisor de RO, 5 V → 3,3 V |
| R4 | 1 k | Limitador del LED |
| D1 | LED 3 mm | Enlace Modbus |
| S1 | Pulsador 6×6 mm, THT | Menú de configuración (CFG) |

14 componentes, 61 pads, 12 redes. La bornera admite AWG18 sin problema: taladro de 1,3 mm
y pad de 2,8 mm.

---

## 2. Lista de pines del módulo

Los 26 pines del WT32-ETH01, con lo que hace cada uno en esta placa. **Ojo con la
numeración de los zócalos**: J2 lleva los pines 1–13 del módulo con su mismo número, pero
los pads de J3 van del 1 al 13 y corresponden a los pines 14–26.

| Pin | Pad | Serigrafía | En esta placa | Va a |
|:-:|:-:|---|---|---|
| 1 | J2.1 | CLK_EN | libre | — |
| 2 | J2.2 | GND | masa | plano GND |
| 3 | J2.3 | 3V3 | libre (salida 3,3 V del módulo) | — |
| 4 | J2.4 | EN | libre (reset, activo a bajo) | — |
| **5** | J2.5 | IO32 | **botón CFG** | S1 → GND |
| **6** | J2.6 | IO33 | **DE + RE̅** | U2 pines 2 y 3 |
| **7** | J2.7 | IO5 | **RO** (entrada serie) | divisor R2/R3 |
| **8** | J2.8 | IO17 | **DI** (salida serie) | U2 pin 4 |
| 9 | J2.9 | GND | masa | plano GND |
| 10 | J2.10 | 3V3 | libre | — |
| 11 | J2.11 | GND | masa | plano GND |
| **12** | J2.12 | 5V | **alimentación** | salida del 7805 |
| 13 | J2.13 | LINK | **libre** — ver §5 | — |
| 14 | J3.1 | GND | masa | plano GND |
| **15** | J3.2 | IO2 | **LED de enlace Modbus** | R4 → D1 |
| 16 | J3.3 | IO4 | libre | — |
| 17 | J3.4 | IO35 | libre (solo entrada, sin pull-up) | — |
| 18 | J3.5 | IO12 | libre — **no cargar a alto al arrancar** | — |
| 19 | J3.6 | IO14 | libre | — |
| 20 | J3.7 | IO15 | libre | — |
| 21 | J3.8 | IO36 | libre (solo entrada) | — |
| 22 | J3.9 | IO39 | libre (solo entrada) | — |
| 23 | J3.10 | GND | masa | plano GND |
| 24 | J3.11 | IO0 | **reservado**: reloj de 50 MHz de la PHY | — |
| 25 | J3.12 | IO3 | libre (RXD0 de consola/programación) | — |
| 26 | J3.13 | IO1 | libre (TXD0 de consola/programación) | — |

Resumen: **se conectan nueve pines** — 5, 6, 7, 8, 12 y 15 como señal o alimentación, y
2, 9, 11, 14 y 23 al plano de masa. El resto queda al aire a propósito.

Coincide con `src/board.h` del firmware. El generador vuelve a comprobarlo en cada
ejecución; si alguien cambia un pin en el firmware y no aquí, falla.

> **El extremo de los pines 13 y 14 es el del RJ45.** Es el dato que fija la orientación
> del módulo sobre la placa, y en esta revisión se corrigió: antes el jack habría quedado
> encima de la bornera. El generador comprueba ahora que el RJ45 sobresalga por el borde
> superior (10,0 mm) y que el extremo de la antena no llegue a la bornera (acaba a 45,5 mm,
> con la bornera a 51,5 mm).

---

## 3. El botón de configuración (S1)

Pulsador de 6×6 mm entre **IO32 y masa**. No lleva nada más: el firmware pone el pull-up
interno (`pinMode(PIN_BUTTON, INPUT_PULLUP)`) y filtra el rebote por software, descartando
pulsaciones de menos de 50 ms.

| Pulsación | Qué hace |
|---|---|
| Corta | Siguiente página del menú |
| 3 s y soltar | Levanta el punto de acceso WiFi de configuración |
| 10 s y soltar | Restaura valores de fábrica y reinicia |

**IO32 es la elección correcta** y no una conveniencia: el propio firmware de fábrica de
Wireless-Tag llama a ese pin `IO32_CFG` en el esquema del módulo. No es pin de strapping,
tiene pull-up interno y no lo usa la PHY.

Dos cosas a tener en cuenta al montar:

1. **Hay 28,4 mm desde la cara del PCB hasta la tapa.** Ningún pulsador llega. La tapa
   lleva un agujero de Ø4,5 mm encima de S1, del tipo que se pulsa con la punta de un
   destornillador de 3 mm. Es lo habitual en un botón de fábrica, que no debe poder
   accionarse por accidente dentro de un tablero. Con un pulsador de vástago largo
   (6×6×13 mm) el recorrido muerto baja a 15 mm.
2. **El menú no tiene pantalla en esta variante.** El firmware actual envía las páginas al
   OLED, que aquí no existe, así que la pulsación corta no hace nada visible. Las de 3 s y
   10 s sí funcionan tal cual. Para que la pulsación corta sirva de algo hay que cambiar
   `dispNextPage()` por algo que se vea: sacar el estado por la consola serie, o parpadear
   el último octeto de la IP en D1.

---

## 4. Tres cosas que cambié respecto a lo pedido

### 4.1 Separación de los zócalos: 22,86 mm, no 24

La cota real del módulo son **22,86 mm** (0,9 pulgadas), verificada contra la huella del
datasheet V1.4. Con 24 mm el módulo sencillamente no entra: son 1,14 mm de desalineación
repartidos en 13 pines. Además 24 / 2,54 = 9,45, o sea que 24 mm ni siquiera cae en la
rejilla de 2,54 en la que están los pines.

### 4.2 Divisor R2 / R3 en RO

No estaba en tu lista, pero es obligatorio. El MAX485 alimentado a 5 V saca **RO a 5 V**,
y esa señal entra en IO5 del ESP32, que es de 3,3 V. Sin divisor se destruye la entrada.
R2 de 1 k y R3 de 2 k la dejan en 3,33 V.

Si prefieres quitar los dos resistores, cambia el MAX485 por un **MAX3485 o SP3485**
(mismo pinout DIP-8) alimentado a 3,3 V desde el propio módulo.

### 4.3 Condensador de salida: 25 V, no 6 V

Pediste 100 µF / 6 V sobre un bus de 5 V. Eso es 1,2× de margen, cuando lo habitual es
1,5× a 2×. Puse 25 V, que no cuesta más ni ocupa mucho más.

---

## 5. El pin LINK (pin 13): qué es y por qué está libre

**No es el enlace Modbus.** Son dos cosas distintas que se llaman igual:

| | Pin 13 "LINK" | Pin 15 "IO2" |
|---|---|---|
| Quién lo mueve | El LAN8720A, por hardware | El firmware |
| Qué indica | Que hay cable Ethernet y enlace físico | Que pasan tramas Modbus válidas |
| En esta placa | **libre** | **D1**, el LED que pediste |

El LED que pediste —"que muestre el enlace del Modbus cuando haya polling entre ambos
extremos"— es D1, sobre IO2. El pin 13 solo dice que el cable está enchufado, aunque no
haya ni un solo registro leído.

### Por qué no lo cargué

Mirando el esquema V1.4 del módulo, el pin 13 es la salida **LED2/nINTSEL** del LAN8720A,
y ya tiene dos cosas colgando:

- el **LED verde del propio RJ45**: ánodo (G+) a AVDD por R52 de 680 Ω, cátodo (G−) a este
  pin. O sea que la PHY **absorbe** corriente: pin a bajo = LED encendido;
- un **pull-up R46 de 10 kΩ a AVDD**, que no está ahí de adorno.

Ese pull-up fija **nINTSEL**, que es un pin de strapping: se lee en el reset y decide si la
PHY toma el reloj de referencia de fuera o lo genera ella. Esta tarjeta tiene su propio
oscilador de 50 MHz, así que nINTSEL tiene que leerse **alto**.

Conclusión práctica: **si cuelgas un LED de ese pin a masa, puedes dejar la tarjeta sin
Ethernet.** El divisor que formarían el LED y su resistencia contra los 10 kΩ puede leerse
como cero en el reset.

### Si aun así lo quieres

Se puede, pero **el LED va a 3,3 V, nunca a masa**:

```
3V3 (pin 3 o 10)  ──[ 1 kΩ ]──►|── LINK (pin 13)
                                ánodo      cátodo
```

Así solo se añade otro camino hacia arriba, que no puede tumbar el strapping. Con 1 kΩ son
unos 1,3 mA, de sobra para un LED de alta eficiencia y muy por debajo de lo que admite la
salida de la PHY.

Dicho eso, **ya tienes ese indicador**: es el LED verde del propio jack, que asoma por la
ventana del chasis. Un segundo LED en la tapa diría exactamente lo mismo y obligaría a un
tercer agujero. Por eso el pin está libre y no hay R5/D2 en la lista de materiales.

---

## 6. El 7805 es el punto débil de esta placa

| Entrada | 150 mA | 250 mA | 350 mA |
|---|---|---|---|
| 9 V | 0,60 W | 1,00 W | 1,40 W |
| 12 V | 1,05 W | 1,75 W | 2,45 W |
| 24 V | 2,85 W | **4,75 W** | **6,65 W** |

El consumo del WT32-ETH01 con Ethernet activo y picos de WiFi está entre 150 y 350 mA.

A 24 V el regulador disipa entre 3 y 7 W. Un TO-220 sin disipador aguanta algo más de 1 W
antes de superar los 100 °C de encapsulado. Dentro de una caja de inoxidable cerrada, el
7805 entra en protección térmica y el equipo se reinicia en bucle.

Tres salidas, de menos a más trabajo:

1. **Alimentar a 9 V.** Dentro del rango que pediste y la disipación baja a 1 W.
2. **Sustituir por un K7805-2000R3.** Convertidor conmutado con el **mismo pinout SIP-3**,
   entra en la misma huella sin tocar la placa. Rendimiento del 90 %, menos de 0,2 W a 24 V.
3. **Dejar el 7805 con disipador** y limitar la entrada a 12 V.

---

## 7. El LED de enlace

D1 está en la posición (10, 50,3) de la placa, que en la caja queda a **Z = −25,0 mm,
Y = −21,3 mm** respecto al centro de la tapa. S1 queda al lado, a Z = −13,8 mm.

Lo mueve IO2, que en el firmware es `PIN_LED_ACT`: se enciende 30 ms con cada trama Modbus
válida. Entre paquetes queda apagado, así que un parpadeo continuo significa que hay
polling en ambos extremos.

**Necesita guía de luz.** Desde la cara del PCB hasta la tapa hay 28,4 mm. Un LED de 3 mm
soldado a ras no llega. Dos opciones: una guía de luz de 3 mm de ese largo, o montar el LED
sobre patillas largas de modo que la cápsula quede a ras de la tapa.

---

## 8. Ruteado

Dos capas, con plano de masa en ambas. No hay vías de señal: todos los componentes son de
agujero pasante, así que cada pad une las dos capas por sí mismo.

| Capa | Nets |
|---|---|
| F.Cu | +5V, RS485_B, P1_RO, P1_DE, RO_RAW, BTN, LED_D, LED_A |
| B.Cu | +VIN, RS485_A, P1_DI |

Tres nets van por la cara inferior porque sus cruces son inevitables en una sola capa: A y
B se cruzan entre el MAX485 y la bornera, y DI tiene que saltar por encima de RO y DE
porque el orden de los pines del MAX485 es el inverso del orden en el módulo.

Anchos: 0,8 mm en alimentación, 0,25 mm en señal, que es lo que cabe entre pads a paso
2,54 con 0,2 mm de holgura.

### Verificación automática

El generador comprueba, antes de escribir el archivo:

- pads que se solapan
- pistas que pasan sobre pads de otra red
- cruces entre pistas de distinta red en la misma capa
- pads con red pero sin pista que los toque
- componentes fuera del contorno
- que el RJ45 sobresalga del borde y la antena no pise la bornera
- que ningún componente que no sea un pasivo tumbado quede bajo el módulo
- que los taladros de fijación no toquen ningún pad
- que los pines de señal coincidan con los `#define` de `src/board.h`

Las nueve pasan. No es decorativo: en esta revisión destaparon que el módulo estaba girado
180° y que R4 era el único componente que quedaba debajo de él.

---

## 9. Lo que esta placa no lleva

- **Sin cabecera de programación ni de consola.** IO1 e IO3 (pines 26 y 25) están libres en
  el zócalo, pero no salen a ningún sitio. La primera grabación hay que hacerla con el
  módulo fuera de la placa, con un adaptador USB-TTL a 3,3 V; después todo va por OTA.
  Si quieres configuración por serie con el equipo montado, hace falta un conector de 6
  pines a IO1, IO3, IO0, EN, 5V y GND: son seis taladros más y ningún componente.
- **Sin protección de entrada.** No hay fusible, ni diodo antiinversión, ni TVS en el bus.
  Si el equipo va a un tablero industrial con maniobra inductiva cerca, merece la pena
  añadir al menos una SM712 entre A, B y GND.

Las dos son decisiones conscientes, no olvidos.

---

## 10. Archivos

| Archivo | Contenido |
|---|---|
| `aymc_carrier_min.kicad_pcb` | Placa ruteada |
| `aymc_carrier_min.kicad_sch` | Esquema |
| `aymc.kicad_sym` | Símbolos |
| `pcb_preview.png` | Vista del trazado |
| `netlist.csv` | 12 redes |
| `bom.csv` | Lista de materiales |
| `tools/gen_pcb.py` | Genera placa, netlist y BOM, y verifica el ruteado |
| `tools/gen_sch.py` | Genera el esquema desde la misma tabla |
| `tools/render_preview.py` | Genera las dos vistas PNG |

Esquema y placa salen de **una sola tabla de componentes y redes**, y la carcasa lee esa
misma tabla para colocar sus ventanas y agujeros. Si cambias algo, cámbialo en `gen_pcb.py`
y vuelve a ejecutar los tres.
