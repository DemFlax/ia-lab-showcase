# Guion de la demo (menos de 90 segundos)

Para grabar, en tu equipo, un vídeo o GIF de un encargo pequeño de principio a
fin. Un encargo real tarda mucho más de 90 segundos, así que se graba por
tramos y se monta: lo que se enseña es real, solo se cortan las esperas.

Los rótulos en pantalla van en inglés, porque quien lo ve es un seleccionador.

## Antes de grabar

1. **Encargo inventado, nunca de un cliente.** Usa la petición del ejemplo de
   este repositorio (`example/job/01-request.md`): un contador de palabras.
   Es pequeño, de tipo escritorio y con una sola tarea de código.
2. **Nada privado en pantalla.**
   - Terminal con un indicador neutro, sin usuario ni ruta:

     ```bash
     PS1='$ '
     ```

   - Sitúate en la carpeta del sistema antes de grabar, para que las órdenes
     usen rutas relativas, y limpia la pantalla:

     ```bash
     clear
     ```

   - En la app de Claude Code, graba solo la ventana de la conversación: la
     barra lateral con otras sesiones y otros encargos, fuera del encuadre.
   - En Telegram, graba solo el chat del bot, no la lista de chats. El aviso
     es de texto fijo y no lleva datos del cliente.
   - No abras `tabla/tareas.csv` ni `tabla/encargos.csv` completos: enseñan
     los demás encargos.
3. **Tamaño de ventana fijo:** 1280x720, letra de la terminal a 16 puntos o
   más. Tema oscuro, para que combine con las imágenes de `assets/`.
4. **Cuota:** comprueba antes que queda cuota en el constructor y en el
   revisor, para que no salga una espera en mitad de la grabación.

## Qué grabar y dónde cortar

Graba cada toma por separado. La columna "Dura" es lo que ocupa en el montaje
final, no lo que tarda en tu equipo.

| N.º | Dura | Ventana | Qué haces | Qué se tiene que ver | Corta cuando |
|---|---|---|---|---|---|
| 1 | 6 s | Imagen fija | Nada: `assets/linkedin/architecture-1200x627.png` a pantalla completa | Rótulo: "A vague request in. A tested beta out." | — |
| 2 | 12 s | App de Claude Code, sesión del orquestador | Pegas la petición vaga y la envías | La petición y, después, la primera pregunta del orquestador con su opción recomendada | Aparece la pregunta. Corta la espera de en medio |
| 3 | 10 s | La misma | Respondes y llega la especificación con sus pruebas de aceptación | El resumen de la especificación y el botón de aprobar | Pulsas "Aprobar" |
| 4 | 8 s | Terminal | Enseñas el sello (orden A) | Las huellas sha256 de las pruebas. Rótulo: "Tests sealed before any code" | Se ven tres o cuatro huellas |
| 5 | 22 s | Terminal | Dejas en pantalla el registro de intentos mientras corre el bucle (orden B) | Van apareciendo las filas: constructor con las pruebas en PASA, revisor con DEFECTOS, constructor intento 2, revisor ACEPTADO. Rótulo: "Builder: GPT-6. Reviewer: Claude. Referee: a program" | Aparece ACEPTADO. Acelera este tramo (8x o más) |
| 6 | 12 s | Terminal, en este repositorio | Cambias un carácter de una prueba sellada y lanzas la comprobación (órdenes C) | "EXAM MODIFIED: no test counts, nothing was run". Rótulo: "Edit a sealed test and nothing counts" | Sale el mensaje |
| 7 | 10 s | Telegram y terminal | Llega el aviso de beta lista; ejecutas la beta sobre un archivo de texto | El aviso de texto fijo y la salida `words: … status: OK` | Sale el resultado |
| 8 | 6 s | Imagen fija | `assets/linkedin/metrics-1200x627.png` | Las cifras. Rótulo: "200 tasks. 54 deliveries. 456 reviews." | — |

Total: 86 segundos. Si te pasas, recorta de la toma 5, que es la que más
aguanta la aceleración.

### Órdenes de cada toma

Sustituye `ENC-AAAAMMDD-NN` por el identificador del encargo de la demo.

**A. El sello (toma 4)**, en la carpeta del sistema:

```bash
python3 -m json.tool expedientes/ENC-AAAAMMDD-NN/pruebas.sello.json | head -20
```

**B. El registro de intentos (toma 5)**, en la carpeta del sistema. Enseña
solo las columnas que cuentan la historia (tarea, rol, perfil, modelo,
esfuerzo, intento, pruebas y veredicto) y se refresca cada 2 segundos:

```bash
watch -n 2 "cut -d, -f2-7,13,14 expedientes/ENC-AAAAMMDD-NN/registros/intentos.csv | column -s, -t"
```

El bucle lo lanza la sesión del orquestador, como siempre; tú no ejecutas
nada más. Empieza a grabar esta toma antes de aprobar, para no perder la
primera fila.

**C. El examen modificado (toma 6)**, en la carpeta de este repositorio. Se
hace con el ejemplo del escaparate y no con el encargo real, para no dejar un
resultado de "examen modificado" en los registros de un encargo:

```bash
python3 example/verify_seal.py
```

```bash
sed -i 's/"750"/"900"/' example/project/acceptance_tests/pa_02_limit.py
```

```bash
python3 example/verify_seal.py
```

En macOS, `sed -i` necesita un argumento vacío detrás: `sed -i '' 's/…/…/' archivo`.

Al terminar la toma, deja el archivo como estaba:

```bash
git checkout -- example/project/acceptance_tests/pa_02_limit.py
```

**D. La beta (toma 7)**, en la carpeta del proyecto entregado, con un texto
tuyo cualquiera:

```bash
python3 wordcount.py articulo.txt --limit 800
```

El nombre del programa y sus opciones serán los que haya decidido el encargo
de la demo; usa los de su `INSTRUCCIONES.md`.

## Con qué grabar

- **Windows 11:** la Herramienta Recortes graba vídeo de una zona de la
  pantalla (Win + Mayús + R). Para grabar una ventana concreta con más control, OBS
  Studio.
- **macOS:** Mayús + Comando + 5, "Grabar parte seleccionada".

Graba a 30 fotogramas por segundo y sin audio. Guarda cada toma en un archivo:
`toma2.mp4`, `toma3.mp4`…

## Montaje con ffmpeg

Recortar una toma (de 0:12 a 0:24) y dejarla a 1280x720 y 30 fotogramas por
segundo, como todas las demás:

```bash
ffmpeg -ss 00:00:12 -to 00:00:24 -i toma2.mp4 -an -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x0f172a,fps=30" -c:v libx264 -crf 20 -pix_fmt yuv420p corte2.mp4
```

Acelerar la toma del bucle 8 veces:

```bash
ffmpeg -i toma5.mp4 -an -vf "setpts=PTS/8,scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x0f172a,fps=30" -c:v libx264 -crf 20 -pix_fmt yuv420p corte5.mp4
```

Convertir una imagen fija en un tramo de 6 segundos, al tamaño del vídeo:

```bash
ffmpeg -loop 1 -t 6 -i assets/linkedin/architecture-1200x627.png -vf "scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2:color=0x0f172a,fps=30" -c:v libx264 -crf 20 -pix_fmt yuv420p corte1.mp4
```

Poner un rótulo abajo en un tramo (cambia el texto en cada uno):

```bash
ffmpeg -i corte4.mp4 -vf "drawtext=text='Tests sealed before any code':fontcolor=white:fontsize=34:box=1:boxcolor=0x0f172a@0.85:boxborderw=14:x=(w-text_w)/2:y=h-90" -c:v libx264 -crf 20 -pix_fmt yuv420p rotulo4.mp4
```

Unir los tramos, en orden. Todos tienen que tener el mismo tamaño (1280x720)
y los mismos fotogramas por segundo. Primero la lista:

```bash
printf "file '%s'\n" corte1.mp4 corte2.mp4 corte3.mp4 rotulo4.mp4 corte5.mp4 corte6.mp4 corte7.mp4 corte8.mp4 > tramos.txt
```

Después la unión:

```bash
ffmpeg -f concat -safe 0 -i tramos.txt -c copy demo.mp4
```

Comprueba la duración (tiene que dar menos de 90):

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 demo.mp4
```

## Pasar a GIF de menos de 10 MB

Dos pasos: primero la paleta de colores del propio vídeo, después el GIF con
esa paleta. Con 8 fotogramas por segundo y 800 píxeles de ancho, una
grabación de terminal de 90 segundos suele quedar por debajo de 10 MB.

```bash
ffmpeg -i demo.mp4 -vf "fps=8,scale=800:-1:flags=lanczos,palettegen=max_colors=128" -y paleta.png
```

```bash
ffmpeg -i demo.mp4 -i paleta.png -lavfi "fps=8,scale=800:-1:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=5" -y demo.gif
```

Comprueba el tamaño:

```bash
ls -lh demo.gif
```

Si pasa de 10 MB, por este orden:

1. Baja a `fps=6` en las dos órdenes.
2. Baja el ancho a `scale=720:-1`.
3. Baja la paleta a `max_colors=64`.
4. Acorta la toma 5.

## Dónde va cada archivo

- **README de este repositorio:** guarda el GIF como `assets/demo.gif` y
  añade bajo el titular de `README.md` y de `README.es.md` la línea
  `![IA_LAB demo](assets/demo.gif)`.
- **LinkedIn:** sube `demo.mp4`, no el GIF: pesa menos y se ve mejor. Las tres
  imágenes de `assets/linkedin/` sirven para una publicación aparte o como
  portada del vídeo.

## Revisión antes de publicar el vídeo

Míralo entero, a pantalla completa y parando en cada corte, y comprueba que
no aparece: ningún nombre de cliente o de proyecto real, ningún identificador
de encargo que no sea el de la demo, ninguna ruta con tu usuario, ningún otro
chat de Telegram y ninguna pestaña o sesión ajena a la demo.
