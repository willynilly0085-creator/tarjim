# tarjim

**Subtitles and dubbing for any video, in your language, on your own computer.**
<!-- languages -->
**English** · [العربية](i18n/ar/README.md) · [Español](i18n/es/README.md) · [Français](i18n/fr/README.md) · [Português](i18n/pt/README.md) · [Deutsch](i18n/de/README.md) · [Русский](i18n/ru/README.md) · [Türkçe](i18n/tr/README.md) · [हिन्दी](i18n/hi/README.md) · [اردو](i18n/ur/README.md) · [Bahasa Indonesia](i18n/id/README.md) · [日本語](i18n/ja/README.md) · [中文](i18n/zh/README.md) · [한국어](i18n/ko/README.md)

Developed by [Indicators](https://indicators.sa/) · [indicators.sa](https://indicators.sa/)

Paste a link or drop a file. tarjim listens, times every line to the moment it is spoken, keeps
each speaker apart, translates into natural speech, and burns the subtitles into the video, writes
an `.srt`, or dubs it with a voice for every speaker.

## What it does

- **Any source:** YouTube, X and other links (yt-dlp), or any video or audio file on your device.
  A link shows the qualities it really offers, with their sizes, before anything downloads; 1080p
  (or the nearest below it) is picked unless you pick another, or the sound alone for a subtitle
  file.
- **34 target languages**, right-to-left and left-to-right. Arabic defaults to a Saudi dialect;
  Modern Standard Arabic is one click away.
- **Careful listening:** the audio is heard three times and every word is voted on, so a single
  mishearing does not reach the subtitle.
- **Exact timing:** words are aligned to the audio on your computer (CTC forced alignment plus
  voice-activity detection). Subtitles never run across a shot cut into the next person's shot.
- **Speaker aware:** dialogue lines with dashes, one line per speaker.
- **Dubbing:** a natural Gemini voice per speaker (matched by pitch), a local voice clone of each
  speaker (VoxCPM2), studio voices, or a voice service you link with your own key: Gemini, ElevenLabs, Fish Audio, OpenAI, Groq (with Saudi Arabic voices), OpenRouter, Together AI, or any address in OpenAI's speech format. A separate voice script writes names as they
  are pronounced and numbers as words, so the voice says them correctly.
- **Three ways to use it:** a right-click menu in the browser ("ترجم للعربية"), a local web page,
  or a chat: add tarjim to the Claude app, Claude Code or Codex and ask it to translate a link.
- **Every setting is yours:** a settings page with seven tabs (look, timing and reading, listening,
  translation, files, dubbing, general), each value checked before it is saved, with presets and
  a reset for each language; your AI reads and changes the same settings from chat. With nothing
  changed, tarjim behaves as it always did.
- **A summary to post:** each finished translation comes with a short text that fits a tweet and a
  longer one for a post anywhere, in the language you translated into, saying only what the video
  says. It shows under the job with a Copy button, arrives on the phone after the video, is saved
  beside the results as `.post.txt`, and your AI reads it from `translation_status`. It costs one
  short extra request to the engine that translated; Settings turns it off.
- **A subtitle file with its clip:** choose the subtitle file alone and a link's clip is saved beside
  it under the same name, with no subtitles and no mark, so the two upload to X together. It is not
  compressed again unless X would refuse its format, and a file already on your computer is not
  copied. The styled `.ass` file is off until you turn it on in Settings.
- **tarjim's mark:** the videos it writes carry its small logo and @Cut_Code in a corner, clear of
  the subtitles (the `.srt` and `.ass` files carry none); Settings turns it off.

## Connect an AI: three ways

| Way | Choices | Notes |
|---|---|---|
| API key | Gemini, OpenAI, Anthropic, OpenRouter, DeepSeek, Qwen, Mistral, Groq, xAI, or any OpenAI-compatible address | Gemini and OpenAI can also listen (speech to text). |
| Your subscription | Claude (through Claude Code), ChatGPT (through Codex), Grok (through Grok Build), Gemini with a Google account (through Antigravity), GitHub Copilot | tarjim runs the vendor's own program with your sign-in. Usage counts against your plan and each vendor's terms apply. A Gemini subscription can also listen, with no key and no listening model on your computer; the other subscriptions cannot take audio. |
| On your computer | Ollama, LM Studio, Jan, llama.cpp, vLLM, KoboldCpp | Found automatically with their models. Nothing leaves your device. |

Pick any model a provider offers. If the chosen engine fails or runs out of quota, tarjim falls
back to the local engine when one is available.

## What your computer needs

The heavy parts are optional. What you need depends on which parts run on your own computer:

| What you use | Graphics card | Memory (RAM) | Free disk |
|---|---|---|---|
| Subtitles with an AI you connect (a Gemini key, a Claude or ChatGPT subscription, any API key) | Not needed | 8 GB | about 6 GB |
| Dubbing with natural or studio voices | Not needed | 8 GB | nothing extra |
| Listening on this computer (the audio never leaves it) | NVIDIA, 8 GB | 16 GB | 5.9 GB more |
| Translating on this computer (Ollama with aya-expanse 8B) | 8 GB | 16 GB | 5.1 GB more |
| Dubbing in each speaker's own voice | NVIDIA, 8 GB | 16 GB | 4.7 GB more |

- **System:** Windows 10 or 11, 64-bit. macOS runs the same code: its tests pass on an Apple M5 Ultra (macOS 27), with subtitles and translation by an AI you connect; listening on the Mac itself still runs on the processor. Linux has not been tested yet.
- **Internet:** for the downloads and for the AI you connect. With listening and translating on
  this computer, jobs run offline once everything is downloaded.
- **Without an NVIDIA card** everything still works on the processor, only much slower; dubbing in
  the speaker's own voice is not practical there.
- **One model at a time:** tarjim frees each model before the next one loads, so the graphics card
  needs room for the largest one (about 6 GB), not for all of them together.
- **Everything on this computer:** about 22 GB of disk.

Measured on Windows 11 with an RTX 5080 (16 GB) and 32 GB of RAM: listening on the card peaked at
6.8 GB of graphics memory, translating with aya-expanse 8B at 5.7 GB and the speaker's own voice at
6.1 GB, about 3 seconds per sentence. Loading the speaker-voice model briefly takes about 11 GB of
RAM before settling at 2.5 GB, which is why it asks for 16 GB. The engine itself (Python with the
graphics-card build of PyTorch) takes about 4 GB of the disk figures above.

## Install on Windows (one file)

You need nothing installed first: no Python, no AI tool, no terminal.

1. Download [tarjim-windows.zip](https://github.com/willynilly0085-creator/tarjim/releases/latest/download/tarjim-windows.zip)
   (the latest release) and unzip it.
2. Open the folder and double-click **install** (`install.cmd`). If Windows asks whether to run
   it, allow it (**Run**, or **More info** then **Run anyway**).
3. Leave the window open until it says "Ready". tarjim's page then opens in your browser, and
   setup continues there: your language, the AI you want to use, and the browser extension.

After that tarjim runs in the background with no window and starts with the computer. A **tarjim**
shortcut on the desktop and in the Start menu opens its page, and starts tarjim first if it has
stopped.

### What the file does, and what it downloads

It downloads about 4 GB, once. tarjim itself is under 2 MB; the rest is what it runs on.

| What is installed | Size | Why |
|---|---|---|
| uv, a small installer tool | 33 MB | Gets Python and the libraries into tarjim's own folder, so nothing else on the computer is touched |
| Python 3.12, when the computer has none | small | tarjim is written in Python; it gets its own copy |
| PyTorch | 2.8 GB with an NVIDIA card, smaller without | Runs the model that places every word at the moment it is spoken, which every job needs, and the listening and voice models if you choose to run them on this computer |
| About 160 other libraries | about 1 GB | Downloading a video from a link, talking to the AI you connect, listening, dubbing, the phone bot |

Then the file starts tarjim, adds it to the programs that start with Windows, puts the shortcut on
the desktop and in the Start menu, and opens the page. It changes nothing else, and needs no administrator rights.

The setup page downloads the rest, and only what your choices need:

| Downloaded by setup | Size | When |
|---|---|---|
| The timing model | 1.2 GB | Always |
| ffmpeg | 80 MB | Always (it reads the video and burns the subtitles) |
| The listening model | 5.9 GB | Only if you choose listening on this computer |
| The speaker-voice model | 4.7 GB | Only if you dub in each speaker's own voice |

With a cloud AI (a Gemini key, or a Gemini, Claude, ChatGPT or Grok subscription) only the first
two are needed: no AI runs on your computer.

To remove tarjim: run `uv tool uninstall tarjim`, then delete the `.tarjim` folder in your user
folder and the shortcuts.

Tested by running the file where uv was not installed: it installed uv and tarjim and started the
engine. Windows 10 was not tested by us.

## Install on macOS or Linux (one line)

Open Terminal and paste:

```bash
curl -fsSL https://github.com/willynilly0085-creator/tarjim/releases/latest/download/install.sh | bash
```

It does what the Windows file does: it gets uv, installs tarjim with the library versions tested
for its release, gets ffmpeg when the computer has none (no password is asked), starts tarjim in
the background, makes it start with the computer and opens its page, where setup continues.

## Install with your AI (one step)

In Claude Code:

```bash
claude plugin marketplace add willynilly0085-creator/tarjim
claude plugin install tarjim@tarjim
```

Then tell your AI "set up tarjim". It installs the engine in the background (the graphics-card
build when you have an NVIDIA card), starts it without any window and opens the setup page. From
then on your AI uses tarjim's tools directly: "translate this link into French and burn the
subtitles", "use my Claude subscription for translation", "switch to the local model". tarjim is a
tool your AI operates, not another assistant to talk to. The plugin needs
[uv](https://docs.astral.sh/uv/).

Other MCP apps (Codex, Cursor, and more): after the engine is installed, add the command
`tarjim-mcp` as an MCP server, for example `codex mcp add tarjim -- tarjim-mcp`. Codex asks you to
approve each tool call; to let tarjim's tools run without asking, add
`default_tools_approval_mode = "approve"` under `[mcp_servers.tarjim]` in `~/.codex/config.toml`.

Tested: a Claude Code session with the plugin read the settings, set the glossary, translated a
YouTube link into Spanish and returned the subtitles; Codex (ChatGPT plan) read the settings and set
the glossary. The ChatGPT website and desktop app cannot reach tools on your computer yet (they
only accept remote MCP servers), so use Codex for ChatGPT.

## Install by hand (Windows)

Needs Python 3.12. Disk, memory and graphics card: see
[What your computer needs](#what-your-computer-needs).

```powershell
git clone https://github.com/willynilly0085-creator/tarjim
cd tarjim
python -m venv .venv
# NVIDIA graphics card: install the CUDA build of PyTorch first (the default one is CPU only)
.venv\Scripts\python -m pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
.venv\Scripts\python -m pip install -e ".[dub]"
.venv\Scripts\tarjim-serve
```

Open <http://127.0.0.1:17653>. The setup page checks your device, connects an AI, and downloads
what you need, including ffmpeg (on Windows it is downloaded and checked against its published
SHA-256). Without a usable graphics card everything still works on the processor, only slower.

**macOS and Linux** follow the same steps with `.venv/bin/...`, plus `brew install ffmpeg` or
`sudo apt install ffmpeg`. On a Mac, keep the tarjim folder outside Desktop, Documents and
Downloads (in your home folder, for example): macOS stops a program that starts with the computer
from reading those folders until you allow it, and tarjim would wait there without a word. The
first finished video asks once to save into Downloads. A key you keep in your shell (`export
VERTEX_API_KEY=...`) is not seen by tarjim when it starts with the computer; paste it on tarjim's
page instead. Linux has not been tested yet.

### Browser extension

tarjim lives in your browser: right-click any video or link and choose **ترجم للعربية** (or your
language), then pick subtitles, burned-in subtitles or dubbing. The popup shows every job's stage
and lets you pause, cancel or open the result.

In Chrome, Edge or Brave open `chrome://extensions`, turn on Developer mode, choose **Load unpacked**
and pick the `~/.tarjim/extension` folder. The extension pairs itself: press **Allow** on the
tarjim page.

The extension also translates text: select any text on a page, right-click and choose
**Translate the selected text** in the same menu (or press Alt+Shift+Y). A card under the selection shows the
translation, made by the engine you connected for your videos; no key is kept in the browser. In
the extension's settings you can have a small button, or the card itself, appear as soon as you
select; the browser asks you first, because tarjim must then be allowed on every page.
Selected text has its own translator, apart from your videos': by default the fastest AI you
connected, or the one you pick on tarjim's page under "Selected text is translated with".

In Firefox (128 or later) open
<https://github.com/willynilly0085-creator/tarjim/releases/latest/download/tarjim-firefox.xpi>
and press **Continue to Installation**, then **Add**. If Firefox saves the file instead, open
`about:addons`, press the gear and choose **Install Add-on From File**. The add-on is signed by
Mozilla, so it stays after Firefox closes, and it updates itself with each release of tarjim.
(To try the add-on from the source instead, `about:debugging#/runtime/this-firefox` loads
`manifest.json` inside `~/.tarjim/extension-firefox` until Firefox closes.)

### Chat

On the setup page, step "Use tarjim from a chat", press **Add** next to the Claude app, Claude Code
or Codex. Your AI can then run the whole tool for you:

- "Translate this link into Arabic and dub it", "what stage is it at?", "pause it", "open the result";
- change the settings: "use my Claude subscription for translation", "switch to the local model",
  "list the AIs I can connect", "make the interface English";
- read the finished subtitles back to you, retry a failed job, or download a missing tool.

Keys are never entered through chat; the AI opens the tarjim page for that.

### Phone

Send a video link to your own Telegram bot from any phone, iPhone or Android, at home or away, and
the translated video comes back in the same chat. In Settings, open **Phone**: make a bot in
BotFather (`/newbot`), paste its token (it stays in your computer's vault), then scan the QR code
with your phone and press Start. The bot answers your account only, and your computer asks
Telegram for new messages, so no port is opened to the internet. The language, result and style
come from Settings; `/mode` in the bot changes the result. Telegram lets bots download videos up to
20 MB and send files up to 50 MB: a larger result is re-encoded to fit, or you get the subtitle
file and the full video stays on your computer. The bot answers while your computer and tarjim are
running.

### Command line

```bash
tarjim video.mp4                 # Arabic (Saudi), burned into the video
tarjim video.mp4 --to fr         # any target language
tarjim video.mp4 --no-burn       # .srt only
```

## Updates

tarjim keeps itself up to date. Once a day the engine asks GitHub for the number of the latest
release: one request that carries nothing about you or your videos. With **Update tarjim
automatically** on (offered during setup, and changeable in Settings), a newer release is installed
in the background while no job is running, and tarjim comes back by itself in a few minutes; the
browser extension reloads itself to match. With it off, the page shows a notice and an **Update
now** button. A copy you run from source (a git clone with uv) updates the same way: it moves to
the release's tag and installs the libraries tested with it. It only moves forward: a clone with
commits of its own is left for you to update with git.

### How its parts stay current

- **yt-dlp**, the part that downloads from video sites, updates itself: sites change every few
  weeks and an old copy stops working with them. Once a day the engine asks PyPI for its latest
  version (one request, nothing about you) and installs a newer one while nothing is downloading.
- **Every other library** is installed at the version tested with your tarjim release, and moves
  only with the next release. Each week newer versions are tested and checked for known
  vulnerabilities before a release takes them. PyTorch follows the build uv picks for your
  graphics card.

Turning **Update tarjim automatically** off stops both. tarjim runs on Python 3.12; a release
says which Python it needs, and an update moves tarjim onto it by itself. The weekly check for
known vulnerabilities covers the versions tarjim uses. To bring a clone's
libraries onto the tested versions by hand:
`uv pip install -c tarjim/constraints.txt --overrides tarjim/overrides.txt -e ".[dub]"`.

### Known library issues

None right now: no library tarjim installs has a published security issue that its tested versions cannot avoid. The six transformers issues listed until 2026-10-23 are fixed, since local listening now uses Transformers' own Qwen3-ASR models. If one appears, **Settings** shows it on the computers it applies to, and the notice goes away by itself when an update installs a fixed version. [SECURITY.md](SECURITY.md#known-library-issues) has the details.

## Privacy and security

- **Keys** are stored in your operating system's encrypted vault (Windows Credential Manager,
  macOS Keychain, Secret Service). The settings file holds none. On a computer that has no such
  vault (some Linux servers), they are kept in the settings file, readable by your account only.
- **What leaves your device** depends on the way you connect: the audio of the clip goes to the
  listening provider you chose, and the text goes to the translation and voice providers you chose.
  When a video of 5 minutes or more is checked and Gemini hears it, short pieces of its sound go to
  Gemini a second time. When such a video already has subtitles drawn on it and Gemini hears or translates
  it, the strips of the picture that hold those subtitles go to Gemini too, to compare with them.
  So that what is written in the scenes can be translated, small grey frames of a video of 5 minutes or
  more, one every two seconds, go to Gemini as well when it hears or translates the video; **Translate
  what is written in the picture** in **Settings** turns that off.
  If you choose a second reviewer for long videos, the text of the video goes to that service as well.
  In local mode nothing leaves: this was measured by watching every connection during a full local
  job, dubbing included (zero external connections). Models load offline; the internet is used
  when you download a tool, and once on your first dub to fetch the small model (80 MB) that
  separates voices from the background. A voice on your computer is never replaced by a cloud
  voice: when a language has no voice on your computer, dubbing stops and says so.
- **The local server** listens on 127.0.0.1 only. Every request needs a token, or the page's
  cookie on a request the browser marks as coming from tarjim's own page; foreign `Host` headers
  are refused (DNS rebinding), websites and pages on other local ports cannot reach it or ask to
  pair, and it serves no file outside its own folders. Other programs running on your computer can
  open the page as you can; tarjim does not protect against them.
- **Copies of your videos** that tarjim keeps to work on are cleared a week after their last use.

See [SECURITY.md](SECURITY.md) to report a problem.

## Model licenses

tarjim's code does not include model weights; you download them from their owners. Some of them
are **not licensed for commercial use**:

| Tool | License | Commercial use |
|---|---|---|
| Timing aligner `MahmoudAshraf/mms-300m-1130-forced-aligner` (required) | CC-BY-NC-4.0 | No |
| Speaker check `Wespeaker/wespeaker-voxceleb-resnet34-LM` (required, comes with timing) | CC-BY-4.0 | Yes |
| Voice clone VoxCPM2 (optional) | Apache-2.0 | Yes |
| Local translation `aya-expanse:8b` (optional) | CC-BY-NC-4.0 | No |
| Local listening Qwen3-ASR-1.7B and Qwen3-ForcedAligner | Apache-2.0 | Yes |
| ffmpeg (LGPL build) | LGPL-2.1 | Yes |
| ffmpeg on macOS and Linux (conda-forge build) | GPL-2.0-or-later | Yes |

The setup page shows each license next to its download.

## Status

Tested on Windows 11 with an RTX 5080, and from a clean install with no graphics support: links and
files, burned subtitles and `.srt`, French and Arabic, pause, resume, cancel and retry, the three
ways to connect (Claude and ChatGPT subscriptions, local Ollama), the chat tools, dubbing in the
speaker's own voice (English into Saudi Arabic) and the security checks above. Not tested yet:
macOS, Linux, and GitHub Copilot and Antigravity subscriptions. The phone bot's video download was
measured against the live Telegram service; the rest of the bot is covered by tests with a
simulated Telegram.

## License

tarjim is free for everyone, companies included: use it, study it, change it and share it, for any
purpose. The one thing not allowed is **selling it**: nobody may sell tarjim, or sell a product or
service (hosting and paid support included) whose value comes from tarjim. See [LICENSE](LICENSE)
(Apache License 2.0 with the Commons Clause).

The models tarjim downloads have their own licenses, and some of them forbid commercial use: check
the model licenses table above before using those models for work.

## Development

```bash
pip install -e ".[dub,dev]"
pytest && ruff check tarjim tests && mypy tarjim
```

Design decisions and measurements are recorded in [docs/decisions.md](docs/decisions.md).
See [CONTRIBUTING.md](CONTRIBUTING.md).
