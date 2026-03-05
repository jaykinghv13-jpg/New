# 🎬 Workflow Reels Telegram + Claude AI

Envía tus ideas de reels por Telegram y recibe automáticamente un guión completo generado por IA (Claude), además de tenerlos registrados en Google Sheets.

## Flujo del Workflow

```
Tú (Telegram) → Bot recibe mensaje → Verifica que eres tú →
Claude AI genera guión → Bot te devuelve el guión →
Guarda en Google Sheets
```

---

## Paso 1: Crear tu Bot de Telegram con @BotFather

1. Abre Telegram y busca **@BotFather**
2. Envíale el comando `/newbot`
3. Elige un nombre para tu bot (ej: `Reels Assistant`)
4. Elige un username para el bot (debe terminar en `bot`, ej: `mis_reels_bot`)
5. BotFather te enviará un **Token** con este formato:
   ```
   1234567890:AAxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
6. **Guarda ese token**, lo necesitarás después

---

## Paso 2: Obtener tu Chat ID de Telegram

Tu número +12462354525 está vinculado a tu cuenta de Telegram. Para que el bot solo responda a ti, necesitas tu Chat ID:

1. Abre Telegram y busca **@userinfobot**
2. Envíale cualquier mensaje
3. Te responderá con tu **Id** (un número, ej: `987654321`)
4. **Guarda ese número**, es tu `TELEGRAM_AUTHORIZED_CHAT_ID`

---

## Paso 3: Obtener la API Key de Claude (Anthropic)

1. Ve a [console.anthropic.com](https://console.anthropic.com/)
2. Crea una cuenta o inicia sesión
3. Ve a **API Keys** y crea una nueva clave
4. **Guarda esa clave** (empieza con `sk-ant-...`)

---

## Paso 4: Preparar Google Sheets (para registro de reels)

1. Ve a [Google Sheets](https://sheets.google.com) y crea una nueva hoja
2. Nombra la primera hoja como **`Reels`**
3. Agrega estas columnas en la fila 1:
   | A | B | C | D | E |
   |---|---|---|---|---|
   | Fecha | Idea_Original | Guion_Generado | Usuario | Estado |
4. Copia el **ID** de la hoja desde la URL:
   ```
   https://docs.google.com/spreadsheets/d/ESTE_ES_EL_ID/edit
   ```

---

## Paso 5: Importar el Workflow en n8n

### Si usas n8n Cloud (recomendado para empezar):
1. Ve a [n8n.io](https://n8n.io) y crea una cuenta gratuita
2. En tu dashboard, haz clic en **"Import from file"**
3. Sube el archivo `workflow_reels_telegram.json` de este repositorio
4. El workflow se importará automáticamente

### Si usas n8n self-hosted:
1. Ve a tu instancia de n8n
2. Menú → **Workflows** → **Import from file**
3. Sube `workflow_reels_telegram.json`

---

## Paso 6: Configurar las Credenciales en n8n

Una vez importado el workflow, configura las credenciales:

### 6.1 - Telegram Bot
1. Haz clic en el nodo **"Telegram Trigger"**
2. En Credentials, selecciona **"Create new credential"**
3. Pega tu **Bot Token** del Paso 1
4. Guarda

### 6.2 - Variables de Entorno en n8n
En **Settings → Variables** (n8n Cloud) o en tu archivo `.env` (self-hosted), agrega:

| Variable | Valor |
|----------|-------|
| `TELEGRAM_AUTHORIZED_CHAT_ID` | Tu Chat ID del Paso 2 |
| `ANTHROPIC_API_KEY` | Tu API Key del Paso 3 |
| `GOOGLE_SHEET_ID` | ID de tu Google Sheet del Paso 4 |

### 6.3 - Google Sheets
1. Haz clic en el nodo **"Guardar en Google Sheets"**
2. En Credentials → **"Create new credential"** → OAuth2
3. Sigue el proceso de autorización con tu cuenta Google

---

## Paso 7: Activar el Webhook de Telegram

1. Activa el workflow en n8n (toggle **Active**)
2. Copia la **URL del webhook** que genera el nodo "Telegram Trigger"
   - Tendrá un formato como: `https://tu-instancia.n8n.io/webhook/telegram-reel-webhook`
3. Registra el webhook en Telegram ejecutando esta URL en tu navegador:
   ```
   https://api.telegram.org/bot<TU_BOT_TOKEN>/setWebhook?url=<URL_DEL_WEBHOOK>
   ```
   Ejemplo:
   ```
   https://api.telegram.org/bot1234567890:AAxxxxx/setWebhook?url=https://tu-instancia.n8n.io/webhook/telegram-reel-webhook
   ```
4. Deberías ver la respuesta: `{"ok":true,"result":true}`

---

## Uso del Bot

Una vez configurado, simplemente envía un mensaje a tu bot de Telegram con tu idea del reel:

### Ejemplos de mensajes:
```
Quiero hacer un reel sobre los 5 errores más comunes al emprender un negocio
```
```
Reel de 30 segundos mostrando una rutina de ejercicios en casa para principiantes
```
```
Video motivacional para emprendedores que quieren dejar su trabajo de 9 a 5
```

### El bot responderá con:
- ✅ Confirmación de que recibió tu idea
- 🎬 Guión completo con escenas, texto hablado y acciones visuales
- 🎵 Sugerencia de música
- 📝 Caption listo para publicar
- #️⃣ Hashtags optimizados
- 📊 Confirmación de que quedó guardado en Google Sheets

---

## Estructura del Workflow

```
[Telegram Trigger]
       ↓
[Es usuario autorizado?]
    ↓         ↓
[Sí]        [No → Mensaje de rechazo]
    ↓
[Confirmar recepción al usuario]
    ↓
[Claude AI - Generar Guión]
    ↓
[Preparar datos]
    ↓           ↓
[Enviar guión]  [Guardar en Google Sheets]
    ↓
[Enviar resumen de registro]
```

---

## Solución de Problemas

**El bot no responde:**
- Verifica que el webhook esté correctamente configurado (Paso 7)
- Asegúrate de que el workflow esté **Activo** en n8n

**Error "No autorizado":**
- Tu Chat ID en `TELEGRAM_AUTHORIZED_CHAT_ID` no coincide con el de tu cuenta
- Vuelve a verificar tu Chat ID con @userinfobot

**Error en Claude AI:**
- Verifica que tu `ANTHROPIC_API_KEY` sea correcta y tenga créditos
- Revisa los logs del workflow en n8n

**Error en Google Sheets:**
- Re-autoriza las credenciales de Google en n8n
- Verifica que la hoja se llame exactamente `Reels` (con mayúscula)

---

## Archivos del Proyecto

```
📁 Proyecto
├── workflow_reels_telegram.json  ← Importar este archivo en n8n
├── .env.example                  ← Plantilla de variables de entorno
├── .gitignore                    ← Archivos ignorados por git
└── README.md                     ← Esta guía
```
