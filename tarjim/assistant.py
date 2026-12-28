"""tarjim as an MCP server: Claude or any MCP client can translate and adjust settings in chat."""
import urllib.parse
from typing import Any

from mcp.server.mcpserver import MCPServer

from tarjim.assistant_http import SLOW, call, fetch_text, wait_for
from tarjim.assistant_prefs import Output, split_output
from tarjim.assistant_prefs import attach as attach_prefs
from tarjim.assistant_quality import LINK_LATE, answer
from tarjim.assistant_settings import attach
from tarjim.assistant_setup import install, start, status

OUTPUTS = {"subtitles": "srt", "burned": "burn", "dubbed": "dub"}
VOICES = ("natural", "clone", "studio", "fish", "fishvoice", "eleven", "elevenclone", "speech")
ACTIONS = ("pause", "resume", "cancel", "remove")
SUBTITLES = (".srt",)
MAX_WAIT = 240

tarjim = MCPServer("tarjim", instructions=(
    "tarjim is a tool on this computer that subtitles and dubs videos, any language to any "
    "language. Start with setup_status. You can change every setting with these tools. "
    "Never take API keys or bot tokens in chat: the person types them on tarjim's page, which "
    "open_tarjim_page opens."))


def mode_for(output: str) -> str:
    kind, _, voice = output.partition("-")
    mode = OUTPUTS.get(kind, "burn")
    chosen = {"natural": "gemini"}.get(voice, voice if voice in VOICES else "gemini")
    return f"dub-{chosen}" if mode == "dub" else mode


@tarjim.tool()
def translate_video(source: str, language: str = "ar", output: Output = "burned",
                    quality: str = "") -> Any:
    """Translate a video from a link (YouTube, X, ...) or a local file path.

    language: target language code such as ar, en, fr, ja. Arabic is Saudi by default;
    use "ar-msa" for Modern Standard Arabic.
    output: "burned" (subtitles inside the video), "subtitles" (an .srt file, and from a
    link the clip itself beside it under the same name, nothing drawn on it) or "dubbed".
    Dubbing takes a voice after a dash: "dubbed" is natural Gemini voices per speaker,
    "dubbed-clone" the speaker's own voice on this computer, "dubbed-studio", "dubbed-fish" cloud
    cloning, "dubbed-fishvoice" Arabic narrator, "dubbed-eleven" ElevenLabs voices,
    "dubbed-elevenclone" the speaker's voice there, "dubbed-speech" a linked voice service.
    Settings for this video only: output as {"result": "burned", "tweaks": {key: value}},
    keys from get_preferences marked per_job; a refused one stops the order with its reason.
    quality (links only): leave it empty the first time. The link is not started; the answer
    lists the qualities it offers, to ask the person. Then call again with their pick: a number
    such as "1080" or "720", "audio" (subtitles only), or "default".
    """
    target, _, dialect = language.partition("-")
    result, tweaks = split_output(output)
    order: dict[str, Any] = {"target": target, "mode": mode_for(result),
                             "dialect": "msa" if dialect == "msa" else "saudi"}
    if tweaks:
        order["tweaks"] = tweaks
    if not source.lower().startswith(("http://", "https://")):
        return call("/jobs/local", {"path": source, **order})
    if quality:
        return call("/jobs", {"url": source, **order, "quality": quality})
    found = call("/links/qualities", {"url": source}, SLOW, LINK_LATE)
    return answer(found, lambda: call("/jobs", {"url": source, **order}), order["mode"] == "srt")


@tarjim.tool()
def list_translations() -> Any:
    """Recent translations with their stage (queued, hearing, timing, translating, done...)."""
    return call("/jobs")


@tarjim.tool()
def translation_status(job_id: str, wait_seconds: int = 0) -> Any:
    """One translation: stage, error, finished files and, once done, "post": a summary ready
    to post (short fits a tweet, long is a fuller post). wait_seconds (up to 240) waits for the
    job to finish first, for assistants that cannot pause on their own."""
    return wait_for(job_id, max(0, min(wait_seconds, MAX_WAIT)))


@tarjim.tool()
def control_translation(job_id: str, action: str) -> Any:
    """Pause, resume or cancel a running translation, retry one that failed or was cancelled,
    listen_again to an ended one (forgets what was heard, for subtitles that missed speech), or
    remove an ended one from the list (its video and subtitle files stay on the computer).
    action: pause, resume, cancel, retry, listen_again or remove."""
    if action == "retry":
        return call(f"/retry/{job_id}", {})
    if action == "listen_again":
        return call(f"/relisten/{job_id}", {})
    if action not in ACTIONS:
        return {"error": "action must be pause, resume, cancel, retry, listen_again or remove"}
    return call(f"/jobs/{job_id}/{action}", {})


@tarjim.tool()
def open_result(job_id: str, how: str = "play") -> Any:
    """Open a finished translation on this computer. how: "play" the video, or "folder" to
    show it in its folder."""
    return call(f"/{'reveal' if how == 'folder' else 'open'}/{job_id}", {})


@tarjim.tool()
def read_subtitles(job_id: str) -> Any:
    """The translated subtitles of a finished job as SRT text, to review or quote them."""
    job = call(f"/jobs/{job_id}")
    files = job.get("files", []) if isinstance(job, dict) else []
    names = [str(f).replace("\\", "/").rsplit("/", 1)[-1] for f in files]
    wanted = [n for n in names if n.endswith(SUBTITLES)]
    if not wanted:
        return {"error": "no subtitles yet", "job": job}
    return fetch_text(f"/files/{job_id}/{urllib.parse.quote(wanted[0])}")


@tarjim.tool()
def list_connections() -> Any:
    """Every way to connect an AI: API providers (key saved or not), subscriptions ("ready" means
    the app is installed, "signed_in" that it can be used now), plans, and AI programs on this
    computer with their models. Also shows which engine listens and which translates now."""
    return call("/connections", wait=SLOW)


@tarjim.tool()
def use_connection(provider: str, model: str = "", local_program: str = "") -> Any:
    """Translate with this provider from now on, optionally with a specific model.

    provider: an id from list_connections, or "local" for the AI on this computer.
    model: any model name the provider offers (leave empty for its default).
    local_program (with "local"): ollama, lmstudio, jan, llamacpp or koboldcpp.
    """
    wanted = {"provider": provider, "model": model, "server": local_program}
    return call("/connections/use", {k: v for k, v in wanted.items() if v}, SLOW)


@tarjim.tool()
def list_tools() -> Any:
    """Programs and models tarjim uses (ffmpeg, local listening, voices...) and whether each
    is installed."""
    return call("/tools")


@tarjim.tool()
def install_tool(tool_id: str) -> Any:
    """Download and install one tool from list_tools, in the background."""
    return call(f"/tools/{tool_id}", {})


@tarjim.tool()
def sign_in(provider: str) -> Any:
    """Open the sign-in window of a subscription (claude, codex, grok, antigravity, copilot) so
    the person can log in with their own account."""
    return call("/connections/sign-in", {"provider": provider})


@tarjim.tool()
def setup_status() -> Any:
    """Is the tarjim engine on this computer running, installed but stopped, being installed,
    or missing? Call this first; it says what to do next."""
    return status()


@tarjim.tool()
def install_tarjim() -> Any:
    """Install and start the tarjim engine in the background (takes minutes). Then use
    setup_status, and open_tarjim_page so the person finishes setup in their browser."""
    return install()


@tarjim.tool()
def start_tarjim() -> Any:
    """Start the installed tarjim engine in the background, without any window."""
    return start()


@tarjim.tool()
def list_languages() -> Any:
    """Languages tarjim can translate into, with their codes."""
    return call("/languages")


attach(tarjim)
attach_prefs(tarjim)


def main() -> None:
    from tarjim.quiet import hide_child_windows

    hide_child_windows()
    tarjim.run(transport="stdio")


if __name__ == "__main__":
    main()
