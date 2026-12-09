# IA_LAB

**Un sistema multiagente que convierte la petición vaga de un cliente en una beta probada y que nunca se fía de un agente cuando dice "está hecho".**

[English version](README.md) · [Cifras](metrics.md) · [Encargo de ejemplo](example/) · [Extractos de código](excerpts/)

Construido y operado por Daniel Moreno. Entre el 25/09/2026 y el 03/12/2026 cerró 200 tareas e hizo 54 entregas en 17 proyectos. El sistema es privado; este repositorio es su escaparate. También preparó la versión pública de [Crewtrail](https://github.com/DemFlax/crewtrail) ([demo](https://crewtrail-demo.web.app)), una plataforma de operaciones para empresas de tours, y la sigue ampliando.

## El problema

Los agentes de programación dicen que han terminado. A veces las pruebas que pasan son pruebas que el propio agente escribió o cambió. A veces el resumen describe código que no está en el diff. A veces las pruebas pasan y el trabajo sigue mal.

El registro de IA_LAB le pone cifra al último caso: en **308 de 456 rondas de revisión**, un revisor de otro proveedor devolvió con defectos código que ya había pasado sus pruebas de aceptación.

## Cómo lo resuelve IA_LAB

- **Entrevista antes que código.** Un orquestador (Claude Opus 5.5 en Claude Code) lee la petición, investiga, pregunta solo lo que no puede deducir y escribe la especificación, el plan de tareas y las pruebas de aceptación. La persona aprueba una vez; esa aprobación es el permiso para todo lo que viene después.
- **Pruebas selladas.** Las pruebas de aceptación se escriben antes que el código y se sellan con sha256. Las ejecuta un programa en un sandbox, sin ningún modelo. Si un archivo sellado cambia, el resultado es "examen modificado" y ninguna prueba cuenta.
- **Un revisor de otro proveedor.** GPT-6 (Codex CLI) construye; Claude Opus revisa contra la especificación, las pruebas y el diff real de git, nunca contra el resumen del constructor.
- **Arbitra un programa.** El revisor marca cada defecto con una clase de una lista cerrada. Cuando constructor y revisor no convergen, un programa decide con esas marcas: reintentar, aceptar con límites conocidos o dejarle la decisión a la persona.
- **El bucle es un programa.** Una máquina de estados sobre un registro de intentos que solo crece decide el siguiente paso, elige el modelo según la dificultad y la cuota que queda, y cierra una tarea solo con las pruebas en verde y la revisión aceptada. Ningún modelo lleva la cuenta.

## Arquitectura

Azul es un modelo de IA. Gris es un programa determinista. Ámbar es la persona. Los diagramas están en inglés.

```mermaid
flowchart LR
    H(["HUMAN<br/>brings the request<br/>approves the spec once<br/>tests the beta"]):::human

    subgraph ORCH["ORCHESTRATOR · Claude Code<br/>Claude Opus 5.5, high effort · Anthropic"]
        direction TB
        O1["Main session<br/>interview and decisions<br/>with the human"]:::ai
        O2["6 phase subagents,<br/>a fresh context each<br/>research · specification<br/>task judge · delivery<br/>code recon · UI study"]:::ai
        O1 --> O2
    end

    subgraph CTRL["CONTROL PLANE<br/>Python and Bash programs · no model involved"]
        direction TB
        P1["1 · Seal<br/>sha256 of every acceptance test"]:::prog
        P2["2 · Task loop and model router<br/>state machine over an append-only attempt log"]:::prog
        P3["3 · Test runner<br/>sealed tests, in a sandbox"]:::prog
        P4["4 · Arbiter<br/>decides by defect class"]:::prog
        P5["5 · Close, deliver, lessons<br/>only with green tests and an accepted review"]:::prog
        G["Guardrails on every agent run<br/>sandbox · write-blocking hooks · pinned CLI versions<br/>per-job quota cap · secret scan · Telegram alerts"]:::prog
        P1 --> P2 --> P3 --> P4 --> P5
        P5 ~~~ G
    end

    subgraph BUILD["BUILDER · Codex CLI · OpenAI"]
        direction TB
        B1["GPT-6 Luna · simple tasks"]:::ai
        B2["GPT-6 Sol · normal and hard tasks"]:::ai
        B3["Out of quota: Claude Sonnet 5,<br/>then Gemini 3.8 Flash"]:::ai
        B1 ~~~ B2 ~~~ B3
    end

    subgraph REV["REVIEWER · Claude Code · Anthropic"]
        R1["Claude Opus 5.5, medium effort<br/>reads the spec, the tests and the real git diff,<br/>never the builder's summary"]:::ai
    end

    H --> ORCH
    ORCH -- "spec, plan,<br/>acceptance tests,<br/>task briefs" --> CTRL
    CTRL <-- "brief and model out,<br/>code back" --> BUILD
    CTRL <-- "spec, tests and diff out,<br/>verdict and classified defects back" --> REV

    classDef ai fill:#38bdf8,stroke:#0284c7,color:#0f172a,stroke-width:1px
    classDef prog fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1px
    classDef human fill:#fbbf24,stroke:#b45309,color:#0f172a,stroke-width:1px
```

Exportados: [PNG](assets/architecture.png) · [SVG](assets/architecture.svg)

| Rol | Con qué funciona | Proveedor |
|---|---|---|
| Orquestador y sus 6 subagentes de fase | Claude Opus 5.5, esfuerzo alto, en Claude Code | Anthropic |
| Constructor | GPT-6 Sol (tareas normales y difíciles) o GPT-6 Luna (tareas sencillas), en Codex CLI | OpenAI |
| Revisor | Claude Opus 5.5, esfuerzo medio, limitado a leer archivos e inspeccionar git | Anthropic |
| Constructores de reserva cuando el principal se queda sin cuota | Claude Sonnet 5 y después Gemini 3.8 Flash | Anthropic, Google |
| Sello, bucle de tareas, enrutado de modelos, ejecución de pruebas, árbitro, cierre, entrega, lecciones y avisos | Python y Bash, sin modelo | ninguno |

## Flujo de un encargo

```mermaid
flowchart TB
    subgraph PRE["BEFORE ANY CODE"]
        direction LR
        A(["Vague client<br/>request"]):::human
        B["Interview and research<br/>asks only what it<br/>cannot deduce"]:::ai
        C["Specification, task plan,<br/>acceptance criteria,<br/>quota cap"]:::ai
        D(["Human approval<br/>the approved plan<br/>is the permission"]):::human
        E["Acceptance tests and<br/>task briefs written"]:::ai
        F["Tests sealed<br/>sha256"]:::prog
        A --> B --> C --> D -- "approved" --> E --> F
        D -. "changes" .-> C
    end

    subgraph LOOP["TASK LOOP · run by a program, one task at a time"]
        direction TB
        G["Pick the builder model<br/>difficulty · attempt number · live quota"]:::prog
        I["Build"]:::ai
        J["Run the sealed tests in a sandbox"]:::prog
        K["Review<br/>spec + tests + real diff"]:::ai
        L["Arbiter<br/>decides by defect class"]:::prog
        N(["Human decides<br/>security, personal data or cost,<br/>or the 6-attempt cap"]):::human
        M["Close the task<br/>table row · commit"]:::prog
        G --> I --> J
        J -- "fail · up to 6 attempts,<br/>stronger model after 3" --> G
        J -- "pass" --> K
        K -- "accepted" --> M
        K -- "defects" --> G
        K -- "defects twice,<br/>or attempt 6" --> L
        L -- "important: retry" --> G
        L -- "only minor, tests green:<br/>accept with known limits" --> M
        L -- "not the program's call" --> N
        N --> G
        M -- "next task" --> G
    end

    subgraph POST["AFTER THE LAST TASK"]
        direction LR
        O["Delivery<br/>docs check · instructions<br/>known limits listed"]:::prog
        Q["Final review<br/>lessons proposed"]:::ai
        R["Rule lists updated<br/>by a program, after an<br/>independent review"]:::prog
        P(["Human tests<br/>the beta"]):::human
        O --> Q --> R --> P
    end

    PRE --> LOOP
    LOOP -- "all tasks closed" --> POST

    classDef ai fill:#38bdf8,stroke:#0284c7,color:#0f172a,stroke-width:1px
    classDef prog fill:#334155,stroke:#94a3b8,color:#f8fafc,stroke-width:1px
    classDef human fill:#fbbf24,stroke:#b45309,color:#0f172a,stroke-width:1px
```

Exportados: [PNG](assets/flow.png) · [SVG](assets/flow.svg)

Tras la aprobación, el sistema trabaja solo y únicamente para por motivos de una lista cerrada, como una decisión de producto sobre seguridad, datos personales o coste, una línea roja (secretos encontrados, un examen modificado), el tope de cuota del encargo, el tope de 6 intentos o la beta lista. Cada parada envía un aviso por Telegram de texto fijo, sin datos del cliente.

[`example/`](example/) recorre un encargo pequeño inventado con todos sus archivos: petición, entrevista, especificación, pruebas selladas, ficha de tarea, una revisión con un defecto, su corrección y la fila de la tabla de tareas. Está en inglés.

## Decisiones de ingeniería

**1. Construyen y revisan proveedores distintos.** El revisor trabaja con la especificación, las pruebas y el repositorio, y lee el diff él mismo. Lo que se revisa no es el resumen del constructor. Una excepción documentada: cuando construye la reserva Claude Sonnet, el revisor Claude va en modo reforzado.

**2. Las pruebas se sellan antes de que empiece el constructor.** Un agente que puede cambiar el examen aprueba cualquier examen. El sello cubre todos los archivos de la carpeta de pruebas y su declaración, y se comprueba antes de ejecutar y otra vez después de cada prueba. Durante la ejecución la carpeta de pruebas se monta en solo lectura y el bytecode de Python se desvía, para que un `.pyc` colocado a mano no sustituya a una prueba sellada. Código: [`excerpts/01_seal_tests.py`](excerpts/01_seal_tests.py).

**3. Arbitra un programa, no un modelo ni el orquestador.** Una versión temprana le mandaba a la persona todos los desacuerdos. Nueve días después se sustituyó: el revisor marca cada defecto (importante, menor, producto) y un programa decide con las marcas, nunca con texto libre. Una revisión cuyas líneas de defecto no llevan una marca válida no cuenta como veredicto y la ronda se repite. Resultado hasta hoy: 85 de 141 arbitrajes los resolvió el programa.

**4. El bucle es una máquina de estados, no una conversación.** Al principio el modelo orquestador llevaba cada tarea, y su sesión más cara llegó a 577.000 tokens de contexto. El trabajo de cada fase pasó a subagentes con contexto nuevo, y el bucle de cada tarea pasó a un programa que lee el registro de intentos e imprime la siguiente acción. Las reglas se imponen en el código, no en instrucciones. La puerta del cierre: [`excerpts/02_close_task_gate.py`](excerpts/02_close_task_gate.py).

**5. Los modelos se reparten por dificultad y por cuota, desde un solo archivo.** Las tareas sencillas van al modelo pequeño; las normales y difíciles, al grande. Tres intentos fallidos suben de modelo; seis paran la tarea. Si el constructor principal se queda sin cuota, el reparto pasa a Claude Sonnet, si la semana de Claude va por debajo de la mitad, y después a Gemini en tareas acotadas. Cada encargo tiene su propio tope de cuota, los esfuerzos máximos están prohibidos y el sistema nunca compra créditos. Configuración: [`excerpts/03_model_routing.jsonc`](excerpts/03_model_routing.jsonc).

**6. Las lecciones las aplica un programa.** Tras cada entrega, el orquestador escribe qué faltó saber en la entrevista y propone cambios de reglas. Las listas de reglas que alimentan las fichas futuras son cortas y tienen tope (5 reglas comunes, 8 por tipo de proyecto), y solo las escribe un programa, después de que un revisor independiente acepte la propuesta. El orquestador tiene denegadas sus herramientas de escritura en esas carpetas.

**7. Las protecciones son cerraduras, no carteles.** Los agentes corren en un sandbox limitado a la carpeta del proyecto. Unos ganchos bloquean escrituras y órdenes antes de que se ejecuten ([`excerpts/04_write_lock_hook.py`](excerpts/04_write_lock_hook.py)). Los lanzadores no arrancan si la versión de la herramienta no es la fijada, y una ejecución para si respondió un modelo distinto. Una tarea no se cierra si un archivo de secretos fuera a entrar en git, y gitleaks analiza el código adoptado y el exportado.

## Cifras

![IA_LAB en cifras](assets/metricas.png)

| | |
|---|---:|
| Tareas cerradas | 200 |
| Entregas (17 encargos nuevos y 37 cambios sobre encargos entregados) | 54 |
| Proyectos | 17 |
| Tipos de trabajo | web, escritorio, trading, continuar código existente, auditoría |
| Rondas de revisión / devueltas con defectos | 456 / 308 |
| Ejecuciones del constructor: GPT-6 Sol / GPT-6 Luna / Claude Sonnet 5 / Gemini 3.8 Flash | 418 / 63 / 59 / 8 |
| Arbitrajes / resueltos por el programa | 141 / 85 |
| Código de orquestación | 78.873 líneas en 33 programas Python y Bash |
| Autocomprobación sin IA, antes de cada commit del sistema | más de 500 comprobaciones (1.247 llamadas de comprobación en el código) |

Todas las cifras son agregados que calcula [`scripts/metricas.py`](scripts/metricas.py) a partir de las tablas privadas de seguimiento, cuyas filas escriben programas. Desglose completo: [`metrics.md`](metrics.md) (en inglés). El porcentaje de tareas aprobadas a la primera no se publica, a propósito.

## Qué haría distinto

- **Partir el núcleo antes.** El plano de control es sobre todo un único archivo Python de unas 41.000 líneas que creció decisión numerada a decisión numerada. Un nombre de función repetido sustituyó una vez a otro sin avisar y paró dos encargos en su primera tarea. El arreglo fue la autocomprobación; módulos con pruebas unitarias desde la primera semana habrían salido más baratos.
- **Empezar por la máquina de estados.** El bucle sin modelo llegó cuando el bucle llevado por un modelo ya había enseñado lo que costaba en contexto. Escribiría primero el registro de intentos y la función del siguiente paso, y pondría los agentes alrededor.
- **Clasificar los defectos desde el primer día.** El arbitraje solo pudo automatizarse cuando cada defecto llevó una clase. Un programa no puede repartir revisiones en texto libre.
- **Separar la referencia de la historia.** La guía de operación es un único archivo de unas 17.000 líneas que mezcla cómo funciona cada cosa con por qué se hizo cada cambio.
- **Medir el coste en una sola unidad.** El sistema funciona con suscripciones, así que mide puntos de cuota semanal y tokens, no dinero. Basta para ponerle un tope a un encargo y no basta para comparar encargos con limpieza.

## Tecnología

| Capa | Qué |
|---|---|
| Orquestador | Claude Code con Claude Opus 5.5: subagentes de proyecto, skills, reglas de permisos y ganchos PreToolUse y SubagentStop |
| Constructor | Codex CLI con GPT-6 Sol y GPT-6 Luna; reservas Claude Sonnet 5 y Gemini 3.8 Flash |
| Revisor | Claude Code con Claude Opus 5.5, limitado a leer archivos e inspeccionar git |
| Plano de control | Python 3 (biblioteca estándar) y Bash; todo el estado en archivos CSV, JSON y Markdown bajo git |
| Aislamiento | sandbox de Codex, bubblewrap, sandbox-runtime de Anthropic, versiones fijadas de las herramientas |
| Comprobaciones | sellos sha256, gitleaks, osv-scanner, Playwright con Chromium sin interfaz y axe-core para las pruebas de aceptación web |
| Avisos | Bot API de Telegram |
| Plataforma | Linux sobre WSL2, git y repositorios privados en GitHub |

## En este repositorio

| Ruta | Contenido |
|---|---|
| [`metrics.md`](metrics.md), [`scripts/metricas.py`](scripts/metricas.py) | Las cifras y el programa que las calcula |
| [`example/`](example/) | Un encargo inventado, de la petición a la tarea cerrada, con una comprobación del sello que se puede ejecutar |
| [`excerpts/`](excerpts/) | Cuatro trozos cortos del código real, cada uno con una nota de qué demuestra |
| [`assets/`](assets/) | Diagramas (Mermaid, PNG, SVG), la tarjeta de cifras y tres imágenes de 1200x627 |
| [`docs/DEMO_SCRIPT.md`](docs/DEMO_SCRIPT.md) | Guion para grabar una demo de 90 segundos |

## Sobre este repositorio

IA_LAB es un repositorio privado: guarda peticiones de clientes, especificaciones y código de proyectos. Aquí no hay nada copiado de él salvo los cuatro extractos de `excerpts/`, que no llevan datos de clientes. El encargo de ejemplo es inventado. Los nombres y versiones de los modelos son los que usaba el sistema en el periodo medido.
