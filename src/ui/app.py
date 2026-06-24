import uuid

import gradio as gr

from src.agent import AgentHandler
from src.models.response_models import Citation, SearchAnswer

handler = AgentHandler()


def _format_references(citations: list[Citation]) -> str:
    if not citations:
        return (
            '<p style="color:#888;font-style:italic;">'
            "Sin referencias para esta respuesta."
            "</p>"
        )

    items: list[str] = []
    for i, c in enumerate(citations, 1):
        items.append(
            '<div style="margin-bottom:14px;border-left:3px solid #CDFF4E;'
            'padding:8px 12px;background:#fafafa;border-radius:0 6px 6px 0;">'
            f'<strong style="color:#393D3F;">{i}. {c.file}</strong><br>'
            f'<span style="color:#666;font-size:0.9em;">&ldquo;{c.quote}&rdquo;</span>'
            '</div>'
        )
    return "".join(items)


async def respond(message: str, history: list[dict], sid: str):
    if message.strip() == "/clear":
        handler.memory.clear(sid)
        yield [], (
            '<p style="color:#888;font-style:italic;">Sesión reiniciada.</p>'
        ), sid, ""
        return

    history = history or []
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": "Buscando en la base de conocimiento…"})
    yield history, "", sid, ""

    try:
        result: SearchAnswer = await handler.run_async(message, sid)
        answer = result.answer
        refs_html = _format_references(result.citations)
    except Exception as exc:
        answer = f"Error: {exc}"
        refs_html = '<p style="color:#c00;">Error al obtener referencias.</p>'

    history[-1]["content"] = answer
    yield history, refs_html, sid, ""


def clear_chat(sid: str):
    handler.memory.clear(sid)
    return (
        [],
        '<p style="color:#888;font-style:italic;">Sesión reiniciada.</p>',
        sid,
        "",
    )


theme = gr.themes.Base(
    primary_hue="lime",
    neutral_hue="neutral",
).set(
    body_background_fill="#FDFDFF",
    body_background_fill_dark="#393D3F",
    body_text_color="#393D3F",
    body_text_color_dark="#FDFDFF",
    background_fill_primary="#FDFDFF",
    background_fill_secondary="#FDFDFF",
    color_accent="#CDFF4E",
    color_accent_soft="#CDFF4E",
    button_primary_background_fill="#CDFF4E",
    button_primary_background_fill_hover="#393D3F",
    button_primary_text_color="#393D3F",
    button_primary_text_color_hover="#CDFF4E",
    button_secondary_background_fill="#393D3F",
    button_secondary_text_color="#CDFF4E",
    button_secondary_background_fill_hover="#FDFDFF",
    button_secondary_text_color_hover="#393D3F",
    input_background_fill="#FDFDFF",
    input_border_color="#393D3F",
    input_border_color_focus="#CDFF4E",
    border_color_primary="#393D3F",
    border_color_accent="#CDFF4E",
    link_text_color="#CDFF4E",
    link_text_color_hover="#393D3F",
    loader_color="#CDFF4E",
    panel_background_fill="#FDFDFF",
)


HEAD = """
<style>
:root {
    --body-text-color: #393D3F !important;
    --body-text-color-dark: #FDFDFF !important;
    --body-text-color-subdued: #666 !important;
    --background-fill-secondary: #FDFDFF !important;
    --background-fill-secondary-dark: #393D3F !important;
    --color-accent-soft: #CDFF4E !important;
    --color-accent-soft-dark: #CDFF4E !important;
    --color-accent: #CDFF4E !important;
    --border-color-accent: #CDFF4E !important;
    --border-color-primary: #393D3F !important;
    --link-text-color: #CDFF4E !important;
    --loader-color: #CDFF4E !important;
}
</style>
"""


CSS = """
.gradio-container { max-width: 100% !important; margin: 0 !important; }
footer { display: none !important; }

.app-header {
    background: #393D3F;
    padding: 20px 28px;
    margin: 0;
}
.app-header h1 { color: #CDFF4E !important; margin: 0; font-size: 1.6em; }
.app-header p  { color: #FDFDFF; margin: 4px 0 0 0; opacity: 0.8; font-size: 0.95em; }

.chat-input textarea { min-height: 52px !important; font-size: 16px !important; resize: none !important; }
"""


def build_app() -> gr.Blocks:
    with gr.Blocks(title="30x-ob Agent", fill_height=True) as app:

        session_id = gr.State(uuid.uuid4().hex[:8])

        with gr.Sidebar(position="right", width=320):
            gr.Markdown("### Referencias")
            references = gr.HTML(
                value='<p style="color:#888;font-style:italic;">'
                "Las referencias aparecerán aquí para cada respuesta."
                "</p>"
            )
            clear_btn = gr.Button("Limpiar Chat", variant="secondary", size="sm")

        gr.HTML(
            '<div class="app-header">'
            '<h1>30x-ob Agent</h1>'
            '<p>Haz preguntas sobre 30X &mdash; el agente busca en la base de '
            "conocimiento y responde con referencias.</p>"
            '</div>'
        )

        chatbot = gr.Chatbot(
            elem_id="main-chat",
            height="calc(100vh - 296px)",
            layout="bubble",
            show_label=False,
        )

        msg = gr.Textbox(
            placeholder="Escribe tu pregunta… (/clear para reiniciar)",
            label="",
            lines=1,
            submit_btn="Enviar",
            autofocus=True,
            elem_classes="chat-input",
            container=False,
        )

        msg.submit(
            respond,
            [msg, chatbot, session_id],
            [chatbot, references, session_id, msg],
        )

        clear_btn.click(
            clear_chat,
            [session_id],
            [chatbot, references, session_id, msg],
        )

    return app


app = build_app()
