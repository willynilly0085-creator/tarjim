# Changelog

## 1.1.50 (2026-12-29)

- **The video's right-click choices stay when text is selected.** With a word selected on the page the
  menu offered only the text's translation. Both are now in one menu: "Translate to Arabic" (or your
  language), then the selected text, subtitles, dubbing or another language. In a feed, a video choice
  made over a post's words takes that post.
- **A subtitle file comes with its clip.** Asking for the `.srt` alone also saves the clip as it is,
  under the same name, ready to upload together. It is not compressed again unless X refuses its format.
  The `.ass` file is off unless you turn it on in **Settings**.
- **A video in which nothing is said is translated from what is written on it**, whatever its length:
  every line of writing becomes a subtitle, placed clear of the original text. It needs Gemini.
- **The downloader keeps itself current in a copy run from source too.** Its yt-dlp stayed at the version
  of the day it was set up, and sites that change stop working with an old one.
- Another program on your computer can show its own buttons through your paired Telegram bot; only that
  program hears what you press.
- Libraries brought up to date: annotated-types, edge-tts, fish-audio-sdk, httpcore2, httpx2, mcp,
  mcp-types, pygments, regex, rpds-py, sphn, sse-starlette and typer. No known vulnerability is new.

## 1.1.49 (2026-12-28)

- **What is written in the picture is translated too.** A letter, a sign, a phone's screen, a title such
  as "Three months later" or a character's name gets its translation at the top while it shows, on a
  small light card that nobody takes for speech. It works in films, anime and ordinary videos of 5
  minutes or more, and needs Gemini as the engine that hears or translates.
- The card covers no face and no writing. When the scene changes under a title that stays up, it moves
  with the cut to where the picture is free. Writing that fills the whole picture gets no card.
- Logos, account names, signs in the background and the maker's own subtitles are left alone, and so is
  what someone reads out loud.
- To turn it off, or change the length it starts from: **Settings**, "Translate what is written in the
  picture".

## 1.1.48 (2026-12-28)

- **The check of a whole translation now starts from 5 minutes, not 30.** Shorter videos stay as fast
  as they were. The length is still a setting ("Check the whole translation when the video is longer
  than (minutes)").
- **Shouts, names and doubtful lines are heard a second time, each on its own**, and so are the
  silences between the lines, where a name called out was often missed. Where the two hearings differ
  the line is heard once more, and if it stays unclear it is listed with its time. This needs Gemini
  as the engine that hears.
- **One list of characters for the whole video.** Every line is read against it: the same name written
  the same way each time, and who is speaking to whom.
- **The maker's own subtitles are found even when they are short, coloured, or on screen only now and
  then.** They are a help to compare with: what is said, the names and the times come from the sound.
  When the video has none, or they could not all be read, the finished video says so.

## 1.1.47 (2026-12-27)

- **In a video of 10 minutes or more, each subtitle line appears whole and in one colour.** Its words no
  longer light up one by one, and speakers no longer have a colour each; when two speak in one subtitle,
  the dash still tells them apart. Shorter videos are as they were. The length is a
  setting ("Show whole lines, not lit word by word, from (minutes)"), and zero keeps the words lighting
  up in every video. It holds wherever the video was sent from: the page, the add-on or the phone.
- **A second reviewer for long videos.** When the whole translation is checked, a subscription you
  choose (ChatGPT, Gemini or Claude) can now read every line at the same time as the engine that
  translates, for its meaning, while the one that hears the sound checks the times. On 25 minutes of a
  film the ChatGPT subscription's strongest model corrected 112 lines and Gemini alone 19. It is under
  "Translation", off until you choose one, and the words of the video are sent to it.
- **The check no longer waits minutes for one slow answer.** A part not answered in time is asked again.

## 1.1.46 (2026-12-27)

- **A long video is checked before it is called done.** For a video of 30 minutes or more, every
  subtitle is looked at once more beside its sound: a wrong meaning, a cut sentence or a word left in
  another language is corrected, a line shown at the wrong moment is moved, and speech without a
  subtitle gets one. On a film of 1 hour 48 minutes this took about a minute.
- **When the maker already wrote subtitles on the video, tarjim compares with them line by line.** They
  are read off the picture while the translation goes on. This needs Gemini as the engine that hears or
  translates; with the others the check goes by what was heard.
- **What is still in doubt is listed with its time.** The finished video says how many lines were
  corrected and when the doubtful ones come up, and a `check.txt` file beside the video gives each of
  them with the reason. If the check could not reach some lines, it says that too.
- The length it starts from is in the settings, under translation. Zero turns it off.

## 1.1.45 (2026-12-27)

- **Japanese subtitles come up when the words are said.** To find each word in the sound, tarjim
  spelled Japanese the way Chinese is read, and numbers written in characters had no spelling at
  all, so words that were heard correctly could be shown seconds away from where they were said, or
  grouped at the wrong moment. Japanese is now read the way it is spoken, and a Japanese word is no
  longer cut in two between subtitles.
- **A sentence nobody could have said is no longer shown.** Asked again about a few seconds of music,
  a listener could answer with a long invented sentence. A line with more words than fit in its time
  is now left out.
- **Long videos finish sooner on strong computers.** A film's subtitles are drawn in several parts
  at the same time when the computer has cores and memory to spare: a film of 1 hour 48 minutes took
  under 7 minutes instead of 16 and a half on an M5 Ultra. Videos from X are downloaded several pieces at
  a time, the second listening on your computer and the search for cuts in the picture now go on while
  the sound is heard, and with a Google Cloud (Vertex) or OpenAI key twice as many parts are heard at
  once.
- **The browser window is never empty.** While tarjim was busy with a long video, the add-on's
  window could stay blank under "connected". It now opens with the video's name, its stage and how
  far it is, from what it last knew, and says the work is going on while it waits for news. The
  percentage also counts while the subtitles are written onto the video.

## 1.1.44 (2026-12-27)

- **What someone says while another person cries out is no longer lost.** When two people shared a
  line and one of them only shouted or gasped, the translation of what the other said could be
  thrown away, and the line was shown in its original language.
- **Shouts and gasps no longer appear in the original language.** A scream such as "うわああ" was
  taken for words nobody had translated. tarjim now asks once more whether an empty line holds any
  words: words are translated, and a sound alone is left out.

## 1.1.43 (2026-12-26)

- **A new video quality: Highest.** Subtitles are drawn on the picture by encoding the video again,
  and sites such as X compress it once more when you post it. With this choice (Settings, video
  quality) the copy you post loses next to nothing, so it stays clearer after the site's own
  compression, most of all for small or weak videos. The files are two to four times larger, so
  the usual quality stays as it was unless you choose this one.

## 1.1.42 (2026-12-26)

- **A video with several voices at once no longer fails.** When a third person began speaking over
  the first, after the second had finished, the translation stopped with the error "'float' object
  is not iterable". Such videos, a commentator over a song for example, are now translated.

## 1.1.41 (2026-12-24)

- **Long videos are translated much faster.** With a Google Cloud (Vertex) or OpenAI key, the parts
  of a long video are now translated at the same time instead of one after another, and twice as
  many are heard at once. Translating a 53-minute video took 36 seconds instead of 3 minutes and
  36 seconds. Who is speaking, and each speaker's colour, stay as they were.
- **A short video no longer waits behind a long one.** With such a key for both listening and
  translating, two videos are worked on together on a computer with 16 GB of memory, and three
  with 32 GB. With a free key, a subscription or a model on your computer they still go one at a
  time.
- **Cancelling a video never touches another one.** A cancel could also remove the next video's
  download from tarjim's working folder. It now removes only its own files.

## 1.1.40 (2026-12-23)

- **Results are never hidden files.** A video whose title begins with a dot, such as one from an
  X account named ".", gave files that macOS and Linux do not show in the folder. The name now
  begins with its first word. Files made before keep their names: in Finder, Command+Shift+Dot
  shows them.
- **The copies tarjim works from are cleared every week, on time.** The videos it fetched and the
  work kept for them went a week after their last use only when the engine started, so they piled
  up while it ran for weeks. It now looks every hour while nothing is being translated. Your
  results folder is still never touched.
- **A library issue is listed in Settings.** CVE-2026-145808 is in a server that comes with
  transformers and that tarjim never starts. The fixed version brings a package that runs code
  from the internet, so tarjim stays on the current one for now.

## 1.1.39 (2026-12-22)

- **New models show up without updating tarjim.** The model lists are now read live for every
  connection. A Google Cloud (Vertex) key, whose own list Google does not open to keys, is asked
  which of Google's published models answer it; Claude and GitHub Copilot subscriptions are read
  from their own programs on your computer, so a new model appears once that program has it. The
  other connections already worked this way. A generation of Gemini that is not out yet is asked
  the right way from its number. The model tarjim suggests is still one it has tested: a new one
  is there to pick, and is never switched to by itself.
- **The engine comes back by itself on macOS.** If it is closed by mistake or stops, it starts
  again within five minutes, as it already did on Windows, and the phone bot with it. It also
  starts after a Python update, which macOS could refuse until now. Turning off "start with the
  computer" on tarjim's page turns this off too. An installed copy gets it at the next sign-in
  after the update. macOS may name it "sh" in its list of background items.
- **Libraries brought up to date** (21 of them) after the checks passed: filelock 4.6.0 to
  4.7.0, fish-audio-sdk 1.16.0 to 1.19.0, google-auth 2.63.6 to 2.63.7, google-genai 3.9.0 to
  3.12.0, huggingface-hub 2.7.0 to 2.8.0, markdown-it-py 4.3.0 to 4.4.0, mcp 2.3.0 to 2.4.0,
  mcp-types 2.3.0 to 2.4.0, multidict 7.2.1 to 7.3.0, opentelemetry-api 1.46.1 to 1.46.2,
  platformdirs 4.15.0 to 4.16.0, protobuf 7.37.0 to 7.37.1, python-multipart 0.0.34 to 0.0.37,
  pyyaml 6.0.4 to 6.0.5, regex 2026.12.10 to 2026.12.19, sse-starlette 3.8.0 to 4.0.1, starlette
  1.10.0 to 1.11.2, tqdm 4.70.1 to 4.70.2, typer 0.29.3 to 0.29.5, urllib3 2.8.0 to 2.8.1, uvicorn
  0.57.0 to 0.58.0.

## 1.1.38 (2026-12-20)

- **No more keychain password boxes on macOS after an update.** tarjim keeps its Python up to
  date, and to the Mac's keychain each new Python is a new program: every saved key (Gemini, the
  Telegram bot, the pairing key) then waited for the login password in a box. A job running in
  the background with nobody at the screen stood still, and the phone bot asked again with every
  link. Keys are now kept through Apple's own `security` tool, which no Python update changes.
  Each key moves there by itself the first time it is read: if a box comes up one last time,
  "Allow" is enough.
- **New installs work again.** torch 2.16 came out on 2026-12-17 without `torch.jit.load`, which
  the voice detector uses to load its model, so anyone who installed or updated tarjim since then
  got an engine that could not hear speech. tarjim now stays on torch 2.15 until the detector
  loads its model another way.

## 1.1.37 (2026-12-15)

- **Libraries brought up to date** (16 of them), released by itself once the checks passed on
  Windows, Linux and the owner's Mac and no known vulnerability was found: filelock 4.3.3 to
  4.6.0, fish-audio-sdk 1.12.0 to 1.16.0, flatbuffers 25.12.19 to 26.12.11, google-auth 2.63.3 to
  2.63.6, google-genai 3.7.0 to 3.9.0, hf-xet 1.8.0 to 1.8.2, huggingface-hub 2.6.0 to 2.7.0, idna
  3.21 to 3.22, librosa 1.0.1 to 1.0.1/1.1.0, narwhals 2.30.0 to 2.31.0, platformdirs 4.14.9 to
  4.15.0, protobuf 7.36.2 to 7.37.0, regex 2026.12.6 to 2026.12.10, scikit-learn 1.9.1 to 1.10.0,
  sse-starlette 3.7.1 to 3.8.0, uvicorn 0.56.0 to 0.57.0.

## 1.1.36 (2026-12-12)

- **Subtitles no longer drift when one hearing ran slow.** A clip is heard three times and the
  hearings are voted on; when they placed the same lines far apart, the hearing with the most
  words stood, even one whose times ran past the end of the clip. On a Chinese phone call one
  hearing ran about 40% slow and lines were shown up to 19 s from where they were said. Now the
  fullest hearing that fits the clip stands: on that call the largest shift fell to about 1 s and
  the lines came back in the order they were said.

## 1.1.35 (2026-12-08)

- **Libraries brought up to date** (5 of them), released by itself once the checks passed on
  Windows, Linux and the owner's Mac and no known vulnerability was found: fish-audio-sdk 1.10.0
  to 1.12.0, httpcore2 2.18.0 to 2.18.1, httpx2 2.18.0 to 2.18.1, regex 2026.12.2 to 2026.12.6,
  uvicorn 0.55.0 to 0.56.0.

## 1.1.34 (2026-12-05)

- **Libraries brought up to date** (13 of them), released by itself once the checks passed on
  Windows, Linux and the owner's Mac and no known vulnerability was found: cryptography 50.0.2 to
  51.0.1, edge-tts 7.4.1 to 7.4.2, filelock 4.3.2 to 4.3.3, fish-audio-sdk 1.7.0 to 1.10.0,
  google-auth 2.63.1 to 2.63.3, google-genai 3.6.1 to 3.7.0, httpcore2 2.16.2 to 2.18.0, httpx2
  2.16.2 to 2.18.0, huggingface-hub 2.5.0 to 2.6.0, idna 3.20 to 3.21, narwhals 2.29.0 to 2.30.0,
  opentelemetry-api 1.45.2 to 1.46.1, regex 2026.11.25 to 2026.12.2.

## 1.1.33 (2026-12-02)

- **Words light up as they are spoken.** Each word of a burned-in subtitle lights as the speech
  reaches it, and a word not yet reached is drawn in its own colour, faded, so nothing is added to
  the picture. A translation does not keep its source's word order, so the light sweeps the
  translation in reading order at the pace of the words the person actually said in that line: it
  stops in their pauses and the line is all lit with their last word. A second speaker's reply
  stays hidden until they begin, then lights at their pace. On by default (Settings, the text's
  look, "Words light up as they are spoken"); .srt files are unchanged.
- **A long clip is heard about four times faster with a paid key.** A clip is heard in pieces of
  about 75 seconds, and they went one after another: the owner's two-hour clip waited about an
  hour and a half before its translation began. With a Vertex AI key or OpenAI, four pieces are
  now heard at the same time; on ten minutes of that clip hearing took 103 seconds instead of 418,
  with the same words heard (2,021 and 2,032). A free key still hears one piece at a time, since
  its low limit per minute would refuse the rest. The log says how many pieces are heard.
- **Libraries brought up to date** (43 of them) after the checks passed on Windows, Linux and the
  owner's Mac, with no known vulnerability: accelerate 1.15.0 to 1.16.0, annotated-doc 0.0.6 to
  0.0.7, certifi 2026.10.23 to 2026.11.20, charset-normalizer 3.5.2 to 3.5.3, cloudpickle 3.1.2 to
  3.1.3, cython 3.3.1 to 3.3.2, decorator 5.3.1 to 5.3.2, demucs 4.1.0 to 4.0.1/4.1.0, dora-search
  new to 0.1.13, edge-tts 7.3.1 to 7.4.1, filelock 4.2.10 to 4.3.2, fish-audio-sdk 1.4.0 to 1.7.0,
  google-auth 2.62.2 to 2.63.1, google-genai 3.3.0 to 3.6.1, httpcore2 2.16.0 to 2.16.2, httpx
  0.28.1 to 0.29.0, httpx-ws 0.9.0 to 0.10.0, httpx2 2.16.0 to 2.16.2, huggingface-hub 2.4.0 to
  2.5.0, librosa 0.11.0/1.0.1 to 1.0.1, nagisa 0.3.1 to 0.3.2, narwhals 2.28.0 to 2.29.0, numpy
  1.26.4/2.5.4 to 2.5.5, omegaconf new to 2.4.0, openunmix new to 1.3.0, packaging 26.3 to 26.4,
  platformdirs 4.14.5 to 4.14.9, pydantic 2.14.3 to 2.14.4, pydantic-core 2.50.4 to 2.50.5,
  python-multipart 0.0.33 to 0.0.34, pyyaml 6.0.3 to 6.0.4, regex 2026.11.9 to 2026.11.25,
  retrying new to 1.4.2, scipy 1.17.1/1.18.1 to 1.18.1, silero-vad 6.2.3 to 6.3, soxr 1.1.0 to
  1.2.0, sse-starlette 3.7.0 to 3.7.1, submitit new to 1.5.4, telethon 1.45.0 to 1.46.0,
  transformers 5.23.0 to 5.24.1, treetable new to 0.2.6, typer 0.29.1 to 0.29.3, uvicorn 0.54.0 to
  0.55.0.

## 1.1.32 (2026-11-26)

- **A man with a raised voice is no longer summarised as a woman.** Iran's president, speaking
  loudly at a children's event, measured about 200 Hz, in the band tarjim called "a woman's
  voice", and the summary said "the (woman) speaker" though the post's title said "a man". A high
  voice is now described as what it is (most often a woman's or a child's, but a man speaking
  loudly reaches it too), and what the title or the subtitles show of a person (a man, a woman,
  a boy, a title, how they are addressed) comes before the voice, in the summary and in the
  translation. On the owner's clip, three summaries out of three now speak of him as a man,
  where three of three before did not.

## 1.1.31 (2026-11-26)

- **An X link no longer fails as "make sure the link works" when X said nothing.** X sometimes
  answers a download made without an account with an empty reply, even for a post it shows to
  everyone; the same link read well a few minutes before and after. tarjim then showed yt-dlp's
  "Failed to parse JSON" under the general download message. Now it waits five seconds and reads
  the post once more with a fresh guest pass, and if X is silent again it says that X gave an
  empty answer, that the link itself is fine, to try again in a few minutes, and offers the
  add-on's «نزّله بدخولي في إكس» for a download with the person's own sign-in.

## 1.1.30 (2026-11-25)

- **Selected text no longer waits a minute now and then.** Google sometimes held one request for
  about a minute and then answered as if nothing happened. When the answer takes more than four
  seconds, tarjim now asks once more and shows whichever answer comes first. Measured on twelve
  short sentences: the slowest took 5.8 seconds, where it took 61 to 70 before.
- **No third colour for two people.** When a short stretch was heard again on its own and the
  voice in it sounded unlike the person's usual voice (a laugh, a moan, a shout), tarjim made it
  a new person with a colour of its own, and could move a few of that person's other short lines
  to it. Such a stretch now goes with whoever is speaking at that moment.

## 1.1.29 (2026-11-25)

- **A post X hides from people who are not signed in now says so.** X answers tarjim, which
  downloads without an account, with an empty placeholder for such a post, and the download used
  to fail as "check that the link works". tarjim now reads X's answer and says what X did, and
  never a reason X did not give.
- **Download such a post with your own X sign-in, if you choose to.** On the failed job, the
  add-on shows "Download with my X sign-in". The first press asks your browser's permission to
  read x.com's cookies; each press then hands only those to your own tarjim for that one download.
  They are kept in memory only, never saved or logged, and sent to no one but X. The add-on's
  settings let you stop it at any time.

## 1.1.28 (2026-11-25)

- **tarjim updates itself only with code signed on its maker's computer.** Each release now
  carries its code with a signature made by a key that never leaves that computer, and tarjim
  checks the signature before installing anything. A release changed on GitHub, or a tag moved to
  other code, is refused: tarjim stays on the version it has and the update says why. This
  update itself still arrives the old way; every one after it is checked.

## 1.1.27 (2026-11-25)

- **The add-on's box no longer slides left and right.** At 125-150% zoom, or when the list of
  jobs grew long enough to scroll, the box came out a little narrower than the 380 pixels it
  asked for and the whole thing could be dragged sideways. It now fits whatever width it gets,
  and the three-way choices (in the video / file / dubbing) break a long word inside their part
  instead of pushing past the edge, in every language.
- **Chrome and Firefox are two equal choices on the add-on's page.** "Browser add-on" in the
  settings asks which browser you use, starting on the one you are reading it in, and shows only
  that browser's steps. In Firefox it is one press on "Install the add-on in Firefox"; Firefox
  used to sit folded under Chrome's steps.
- **The setup sections keep the settings list beside them on wide screens again.** 1.1.25 showed
  engines, keys, tools and the rest in one column with the list above them.

## 1.1.26 (2026-11-25)

- **On a Mac with an Apple chip, tarjim uses the chip's graphics.** Timing is about 6 times
  faster, listening on your computer about 4 times, and separating voices for dubbing about 7
  times, with the same result as before: same words, same times.
- **The next link downloads while the job before it is still working.** It used to wait until
  that job finished. Pausing or cancelling a job that is waiting stops its download at once.
- **On a Mac, each line stays with the speaker who said it.** The check that puts a line back
  with its speaker when the listener mixed two people up never ran on a Mac. It runs now.
- **Fewer "she" for a man.** A speaker whose voice could not be told from the sound used to be
  left to the translator's guess. Now the translator goes by what the lines say, and otherwise
  uses the usual form for someone not known (in Arabic, the masculine).
- **GitHub Copilot gets no tools when it translates.** It could run commands while reading a
  video's words; now it only answers. An older Copilot is asked to update instead.
- **Safer setup and links:** the Mac and Linux installer checks the file it downloads before
  using it, links that point inside your own network are refused, and the update's state shows
  any library that is not at the version tested with the release.

## 1.1.25 (2026-11-25)

- **Settings in one place, in clear groups.** tarjim's page had two settings screens: the tabs,
  and a long page of engines, keys and tools you reached from a link inside "General". Both now
  share one list at the side, in three groups: subtitles on the video, how it works, and tarjim
  and your computer. Engines, keys, tools, voices, the add-on and the phone open one section at a
  time and save exactly as before; "Save changes" shows only where it saves something.
- **The subtitle look in titled parts:** text, background and outline, position and fade,
  speakers, and the tarjim mark, each with its finer options folded under it. Timing and reading
  is in reading, line duration and shot changes. Ready sets show on these two tabs only, the ones
  they change; "Reset everything" moved up beside Back. No setting was removed.
- **The add-on's settings under headings** (tarjim on your computer, selected text, advanced),
  with a new button that opens all of tarjim's settings.

## 1.1.24 (2026-11-22)

- **One line installs tarjim on a Mac or on Linux.** Paste
  `curl -fsSL https://github.com/willynilly0085-creator/tarjim/releases/latest/download/install.sh | bash`
  in Terminal: it does what the Windows file does, gets ffmpeg too when the computer has none
  (without asking for a password), starts tarjim and opens its page.
- **Windows has its own download:** `tarjim-windows.zip` on the release page, the same folder with
  `install.cmd` that the green Code button gave. Every release now carries it and `install.sh`,
  and GitHub counts how many times each is downloaded.
- **On a Mac, tarjim started with the computer finds its programs and writes its log.** It used
  to get only the system's own folders, so the subscription programs, uv and ffmpeg in your home
  folder were not found, and what it printed was lost.

## 1.1.23 (2026-11-22)

- **A quiet request for a star on GitHub.** After five translations that finished, the add-on
  and tarjim's page show a small note between Translate and your recent jobs, asking for a star
  on GitHub. It offers three choices: give a star, remind me later (it comes back after two
  weeks), or no thanks (it never comes back). A star is given only when you press the button:
  if GitHub's own command-line tool (`gh`) is installed and signed in on your computer, tarjim
  stars with it and says thank you; otherwise it opens tarjim's page on GitHub for you to press
  Star there. The note never shows while a job is running. Your answer is kept on your computer
  only, nothing is sent anywhere but GitHub, and nothing is tracked. The number five is set in
  one place (`tarjim/star.py`), and so is the two-week wait.

There is no 1.1.22: Mozilla already held a Firefox add-on signed under that number without
the change above.

## 1.1.21 (2026-11-20)

- **A part tarjim needs that is not on the computer is named as such.** When a model tarjim
  uses for listening or timing had never been downloaded, the job said the video could not be
  downloaded from its link. It now says a part is missing and where to get it, on the page, in
  the add-on and on the phone.
- **Your add-on choices follow you to another browser or computer.** The language, the dialect,
  what comes out (subtitles on the video, a subtitle file or dubbing), the voice, and how
  selected text is translated used to stay in the browser where you picked them, so a new
  browser started from the defaults. tarjim now keeps them too, and a browser you add takes
  them as soon as it is connected. Each browser can still change its own afterwards.

There is no 1.1.20: its Firefox add-on was signed before the change above was in it.

## 1.1.19 (2026-11-20)

- **First run on a Mac.** tarjim's whole test suite now passes on macOS (an Apple M5 Ultra).
  Two things were found and fixed: after moving to a newer Python, tarjim crashed on a Mac while
  checking whether its old environment was still in use (macOS does not show a program's open
  files the way Windows and Linux do), and a test assumed Linux's place for the Claude app's
  settings. The installation notes now say where to keep tarjim on a Mac and why.

## 1.1.18 (2026-11-19)

- **Pages already open keep translating what you select after the add-on updates.** With "A
  button by the text" or "As I select", a page that was open while the add-on updated itself
  stopped offering a translation until you reloaded it. The updated add-on now puts its own copy
  into every open page at once. Pages the browser keeps from add-ons are left alone.

## 1.1.17 (2026-11-19)

- **No more "Extension context invalidated" errors on pages left open while the add-on
  updates.** The part of the add-on that watches what you select stayed in every open page after
  the add-on updated itself or was turned off, and threw this error the next time you selected
  something. It now notices it was left behind, stops listening, and makes way for the updated
  add-on's own copy. Nothing was lost or sent: the error only filled the add-on's error list.

## 1.1.16 (2026-11-19)

- **A finished job says when the model you picked is not the one that translated it.** If you
  picked a Gemini model your key does not offer (Google answers 400, 403 or 404), tarjim
  translated with Gemini 3.8 Flash or the next model of its list, while the page and the
  extension kept showing your pick; only the job's log said otherwise. The same happened with an
  Antigravity effort answered by its lighter variant, a Codex model your account refused, and a
  job your backup AI translated after your chosen one failed. The job's notes on tarjim's page,
  and its line in the extension, now name both: the model that translated (or part of the
  video), and the one you picked. It is a quiet note: the job still reads as done.

## 1.1.15 (2026-11-19)

- **An assistant's setup test no longer fails without a word.** Asked from chat, test_setup
  could end with only "Error executing tool test_setup" while the test was still going: it asks
  your translator to translate one sentence, which can take a minute (measured with Gemini 4
  Hydrogen by key: 2 to 47 seconds), and the tool gave up at 30. It now waits as long as tarjim
  itself waits for an AI, and if the AI still has not answered it says so and what to do: ask
  again in a few minutes, or pick a faster model or another translator.
- **Other assistant tools wait for slow work too.** Reading a link's qualities, listing
  connections or a provider's models, choosing a translator, starting or finding an AI on this
  computer, installing a subscription's program and the setup plan can each ask a program or a
  site first, and some took longer than 30 seconds. They now wait up to two minutes, and say
  plainly that tarjim is still working rather than failing.

## 1.1.14 (2026-11-16)

- **A Google Cloud (Vertex AI) key now reaches Gemini 4.** With such a key, picking Gemini 4
  Carbon, Argon or Hydrogen translated with Gemini 3.8 Flash instead, and nothing said so.
  Google answers a Vertex key from the project's own region, and the new models are only at its
  global location; tarjim now asks there for a model your region lacks. Nothing changes for a
  Gemini API key from AI Studio.
- **Automatic selected text stays fast whatever model your videos use.** With "Automatic (the
  fastest you have)", an AI connected with a key is now asked with its lightest model, not the
  model you picked for videos (measured on Gemini: 1.5 to 4 seconds against 3.4 to 9). Pick a
  translator and model for selected text yourself and it is asked exactly as picked.

## 1.1.13 (2026-11-16)

- **Selected text is translated much sooner.** It used to wait 10 to 12 seconds on a
  subscription. Now tarjim asks the AI that answers soonest: one you connected with a key (about
  2 seconds, sometimes more), otherwise your subscription's lighter model. Your videos keep the
  model you picked for them.
- **Selected text has its own translator and model.** On tarjim's page, under the line that
  says who translates your videos, a second line says who translates the text you select:
  "Automatic (the fastest you have)", or any translator and model you pick, a subscription, a
  key or an AI on this computer. An assistant can set it too (selected_text_translator).
- With a Gemini subscription through Antigravity, Google's program is now kept ready for the
  next selection instead of being started for each one. It answers one text and is closed, so
  nothing you selected is remembered; it is closed for good after five minutes without use.
- tarjim no longer spends two seconds of every selected text asking whether the AI on this
  computer is running: it asks only when the first translator failed.
- If your videos are translated by an AI on this computer, selected text stays on it too:
  nothing you select is sent out unless you pick another translator for it yourself.

## 1.1.12 (2026-11-15)

- **Translate the text you select on any page.** Select text, right-click and choose
  "Translate the selected text" (or press Alt+Shift+Y): a small card under the selection shows
  its translation into your language, with a Copy button. The translation is made by the same
  engine you connected for your videos, through tarjim on your computer: no key is kept in the
  browser, and nothing is shortened. Text already in your language is translated into English
  (into Arabic when your language is English).
- In the extension's settings, "Translating selected text" can be set to show a small button by
  whatever you select, or the card right away. Either one makes the browser ask you first, since
  tarjim must then be allowed on every page; until you choose it, tarjim reads no page at all.
- A page cannot spend your translations: only your own mouse and keys count as selecting, and
  translations nobody clicked for are held to ten a minute. Past that the card shows its
  Translate button and waits for your click.
- There is no 1.1.11: it was never released.

## 1.1.10 (2026-11-15)

- **An engine that restarts onto new code no longer leaves no engine at all.** An engine whose
  code changed starts a copy of itself and closes. Twice the copy was refused the port within a
  second of its start and closed too: nothing was left running, the phone bot went quiet and the
  extension found no engine until tarjim was started by hand. The copy now keeps asking for the
  port for half a minute, and writes in the log what it saw.

## 1.1.9 (2026-11-15)

- **The Firefox add-on stays.** Firefox keeps for good only an add-on Mozilla has signed, so the
  one loaded from a folder was gone every time Firefox closed and had to be added again by hand.
  Each release now carries the add-on signed by Mozilla (`tarjim-firefox.xpi`): open its link in
  Firefox, press Continue to Installation and Add, once. It stays, and it updates itself with
  each release. The setup page and the README give the link instead of the temporary way.

## 1.1.8 (2026-11-15)

- **A link that cannot be read no longer stops every job after it.** tarjim downloads one
  link at a time. When reading a link never returned (the fault fixed in 1.1.7), the job
  stayed on "downloading" for good, every job after it waited behind it, and the engine,
  never idle, could not restart itself onto the fix: it had to be stopped by hand. Reading
  the link before a download is now given up after two minutes; the job fails with "could
  not download the video from that link" and the next one starts.

## 1.1.7 (2026-11-15)

- **A YouTube link no longer stays on "reading the qualities" for good.** On Windows the engine
  that starts when you sign in was left working in Windows' own system folder, where nothing
  can be written. YouTube now makes the downloader test some formats before it offers them,
  the test keeps a small file in the folder the program works in, and there it never
  returned: the phone bot and the page stayed on "reading the qualities", a download of such
  a link would have hung the same way, and the engine kept a processor core busy until it was
  restarted. Now the engine works from tarjim's own folder wherever it was started, the
  downloader is told to keep its test files in the temporary folder, and reading a link's
  qualities is given up after 40 seconds whatever keeps it, so the link goes on with the
  usual quality instead of waiting. Read again from that system folder, the same link gave its
  six qualities in 3 seconds and downloaded.

## 1.1.6 (2026-11-15)

- **The summary to post writes about a woman as a woman.** A clip in which a woman speaks was
  summarised "the speaker points out" in the masculine. tarjim had measured her voice and told
  the summary's writer, by her label; but the lines it was given carried no labels, so it could
  not know which words were hers, and it was told to follow the voices only where a speaker
  talks about themself. Now each line goes under its speaker's label when the voices were
  measured, and the writer is told to write about a speaker in the gender of that speaker's
  voice. Asked three times of the same clip, it wrote her in the feminine three times, and the
  man who announces in it in the masculine.

## 1.1.5 (2026-11-15)

- **A subtitle no longer sits on the video's own captions when they take a second line.** A
  video that carries captions of its own gets its subtitles lifted above them, once for the
  whole video. When those captions took a second line for one sentence, the line said then was
  drawn right on it, and neither could be read: a video already lifted moved no line at all,
  and text that is up only about as long as one line was looked at once, so it was never taken
  for text that stays. Now such a line is looked at just inside its start and its end, and in a
  lifted video it goes above text that stands right on the video's own captions. Words that
  are only part of the scene (a wall behind a speaker) still move nothing. A line under a
  second long counts text that is there at both its ends.
- **The summary to post no longer names the account that shared the clip.** A link from X is
  titled with the account's name and then its words, and the summary took that name for the
  person in the clip ("in a clip by ..."), a name nobody in the clip says. The summary is now
  told what the video is called without the account that posted it, and names a person only
  when the subtitles or the title do.

## 1.1.4 (2026-11-14)

- **Names are heard right when tarjim knows them before it listens.** A listener that has never
  met a name writes the nearest thing it knows, the same way every time, so nothing could catch
  it: "Lakkha Singh" came out "Naka Singh", "Casa Branca" came out "Casablanca", and the
  translation of a wrong name is wrong. Now the listener is told what is known of a clip before
  it hears it: the title, the channel and the description of a link, the name of a file you
  gave, and the terms of your glossary. It is told to use them only to write what it hears, and
  never to write a name nobody says. Measured on real speech, the clips heard afresh with a
  title and a description as people write them: every name that had been wrong came out right,
  and of the names in the description that nobody says, none was written, under noise too.
  No extra request. The listener on your own computer and OpenAI's are not told yet.

## 1.1.3 (2026-11-14)

- **Lines are put where they are said, on every computer.** The listener writes what was said
  far better than when: three hearings of one 90-second Arabic clip came back on three clocks,
  the lines were put up to 13 seconds before their speech, three sentences were pressed into
  the time of one and written a second time further on. Until now only the listener on your own
  computer corrected a line's time; it reads some languages poorly and a weak computer does not
  run it. Now the sound itself is asked: each stretch's lines are searched once more in its
  sound, in their order, and a line not heard where the listener put it goes where it is
  heard. No extra listening and no extra request. Measured on real recorded speech with the
  same hearings before and after (12 clips, 26 minutes, Arabic, English and French, clean, over
  noise, over music, two voices): words wrong 147 to 87 of 3115, words shown outside their own
  sentence 58 to 0, and that Arabic clip from a third of its words wrong to 2 of 140. No clip
  got worse.
- **The lines listed for their hearing are the ones worth looking at.** A line is now listed
  when any of its words was written by one hearing only. Measured on real speech in 12
  languages: three in four listed lines hold a word that was not said, and the list covers
  twice as many of the sentences whose meaning the hearing spoiled as the first rule did. A
  word every hearing got wrong the same way cannot be seen this way.
- A listening request that hangs is now said in the log, with how long it was kept.
- **A way to measure tarjim on real speech** (`scripts/real`): recorded sentences that come
  with what was said and a translator's version (FLEURS), put together into clips whose timing
  is known, run through tarjim as a job runs, and scored on the three things a subtitle owes:
  heard right, means what was said, on screen while it is said. It found the fault above on its
  first run.

## 1.1.2 (2026-11-14)

- **The end of a clip longer than a minute is no longer lost.** A cloud listener asked for
  seconds sometimes writes the times after the first minute as minutes and seconds with the
  colon left out: 1:09 comes back as 109, forty seconds late. On a real 96-second clip two of
  the three hearings did so, they outvoted the one that was right, and the last third of the
  clip was shown as a few misheard words. Such a hearing is now recognised and read back whole
  before the hearings are compared, and the line said across the minute ends where it was said.
- **A slip of the tongue is not translated word for word.** Asked for the complete translation,
  a model wrote "And then he, the issue was" as "ثم هو، كانت القضية". A word the speaker starts,
  breaks off and says again is now written once; nothing of the meaning is left out.
- **Eastern digits and "?!" kept together now do what they say.** Both choices in Settings were
  undone by a later step whatever was picked: ٣ was turned back to 3 and ؟! made one mark.
- **tarjim starts with the computer for a user whose Windows name has Arabic letters.** The small
  start-up script and the file the browser wakes the engine with were written in a way Windows
  does not read such a path in, so the engine was not found. Both are written again by
  themselves the first time this version runs.
- **An update that failed is not tried again every minute.** It was started again a minute
  after every start of the engine, closing it each time; now once a day, and from the page
  whenever you ask.
- **The video is ready sooner.** The summary to post is written while the subtitles are being
  put on the picture, not before: with a slow model that was up to half a minute of waiting.
- **The job's log says which engine wrote the translation**, and how many lines each one wrote
  when a second engine had to help.
- **A finished job says which lines it is not sure of.** Every line used to be shown with the
  same confidence. Now the job lists, quietly under its row: lines whose words only one hearing
  wrote (one pass of three, with nothing else to back it), translations in which a number or a
  name from your glossary is missing or which are much shorter than what was said, and lines
  that may come up before or after their speech. A clip heard only once, with nothing to
  compare it with, says so. These are places to look, found with no extra listening and no
  extra request; how often a listed line is really wrong has not been measured yet.
- A time that is not a number in a listener's answer is no longer taken for a line, and a copy
  of the extension installed from a store is not reloaded every hour.

## 1.1.1 (2026-11-14)

- **Words are no longer pulled away from where they are said.** Under music or noise the voice
  detector misses speech, and the timing step would not place a word where the detector heard
  none: on a real clip a question was shown ten seconds before it was asked. The listener's
  times are now the fence a word stays inside, the aligner finds the exact moment inside it, and
  the detector only helps to choose. One speech map is made for each clip, from the detector and
  from the letters the aligner hears, and every step reads it.
- **A line the listener timed late goes back to its place.** A line was moved to where its words
  were heard only from two seconds of difference, while the aligner looks one second either side
  of it; a line 1.9 seconds late was moved by nobody.
- **Words heard on this computer are used only where the sound confirms them.** A word given a
  length nobody can say it in (one word lasting four seconds) no longer counts as speech, so it
  no longer sends the clip to be heard again and adds repeated or misheard lines.
- **Speakers keep their names across the pieces of a long clip**, each later piece hearing the
  end of the one before it, and a line can be given to the speaker whose voice it is (a small
  voice-print model, 25 MB, fetched by itself the first time; without it nothing changes).
- **Replies and overlapping talk:** a short reply is shown with the sentence it answers, two
  people talking over each other never give a subtitle too fast to read, and a line repeated by
  the listener is dropped.
- **A settings page** in tarjim itself, seven tabs and 69 settings (look, timing and reading,
  listening, translation, files, dubbing, general), each checked before it is saved and each
  reaching the step it names; presets, a reset per language, and the same settings from chat.
  With nothing changed tarjim behaves as before.
- **A summary to post** with each translation: a short text that fits a tweet and a longer one,
  under the finished job with a Copy button, on the phone after the video, beside the results
  as `.post.txt`, and in `translation_status` for your AI. Settings turns it off.
- **What a job knows is wrong it now says:** a finished job lists the problems tarjim found in
  its own work (speech left without words, a line shown too fast), instead of looking done.
- A limit on paid requests and seconds of sound for each job, so a hard clip cannot be heard
  again without end.
- **The translation leaves nothing out.** tarjim used to ask for each line to fit what its time
  lets a reader read, and to be condensed when the time is short, as subtitlers do. It now asks
  for everything that is said, in full. On four made-up lines the fitted translation dropped
  "new", "some papers" and "nobody else"; the complete one kept them all, and ran longer than a
  comfortable read, which the job lists. "Fitted to the time" stays as a choice in Settings.
- **A line too long to read in its time stays up longer** before the job lists it: into the
  silence after it, never onto the next line or past a cut of the picture; no word changes.
  A second step, off unless turned on, asks the engine that translated for the line once more,
  shorter; it never runs with a complete translation.
- **The limit on hearing missed speech again is a setting.** On an 18-minute clip it left ten
  stretches without words; "No limit" hears every one again, whatever it costs.
- **A man is no longer translated as a woman because of his name.** A man called Andrea came
  out as a woman, in the subtitles and in the summary: an engine that only reads the lines
  guessed from the name. tarjim now measures each speaker's voice from the clip's own sound, on
  this computer, and tells the translator and the summary whose voice is a man's and whose a
  woman's; a voice between the two is left unsaid. With the same made-up lines Gemini 4
  Hydrogen wrote the feminine forms when told nothing and the masculine ones when told the voice.
- **Gemini 4 can be picked, and the model you pick is the model asked.** With a Gemini
  subscription tarjim translated with the low variant of whatever was picked; it now asks the
  picked one, and its low variant only if that fails. Measured on sixteen made-up lines with
  traps (idioms, negation, a river's bank): Gemini 4 Hydrogen (High) was right on all sixteen
  in 31 s, Hydrogen (Low) took the bank for a money bank in 12 s, and Gemini 3.8 Flash by a
  key was weak on one line in 6 s. For hearing, Hydrogen and 3.8 Flash heard the same words
  on five made-up clips (94% to 100%). Gemini 4 and Gemini 3.1 Pro are also in the list for a
  Vertex key, and a model a key does not have is passed over at once, where it used to be
  asked three times.
- **Libraries brought up to date** (13 of them): Google's Gemini library 3.0 to 3.3,
  Transformers 5.23, ONNX Runtime 1.32 and others, each run through every test and a whole
  translation heard by Gemini before release. None fixes a published vulnerability.
- **The extension runs in Firefox** (128 or later): tarjim keeps a second folder with a manifest
  Firefox reads, tells Firefox it may start a stopped engine once its add-on was allowed, and the
  setup page gives the steps. Until Mozilla has signed a build it is loaded as a temporary
  add-on, which Firefox drops when it closes. Not run in Firefox by us yet.
- **The browser extension shows the summary too**, and says when a translation has things to
  check; before, only tarjim's page did.
- **The graphics card is given back sooner.** After each heavy step tarjim returns what it no
  longer uses (on a 7-minute clip it held 12.5 GB with 6.3 GB in use, until it had been idle for
  five minutes), and the voice print runs on the card when there is one (0.2 s against 1.6 s).
  Measured on the same clip, the rest of what runs on the processor is not worth moving: the
  voice detector takes 2.4 s, and burning takes the same 27 s whether the picture is decoded,
  enlarged and drawn on the processor or on the card, since the card's encoder sets the pace.

Checked: 2671 tests. The timing step on 18 made-up clips with known word times (about 5000
words): words more than half a second from their place, 1.0.70 against this release: 54 to 0
with the true line times, 120 to 0 with every line two seconds late; more than five seconds:
13 and 42 to 0. The whole pipeline (342 synthetic cells of clip, fault and setting) ran with no failure and, against the branch before the merge, moved one cell (one speaker flip). A whole job on the made-up clip of speech over a loud bed, heard by Gemini: 245 of 245 words, median 0.06 s from their place, one word over half a second (0.53 s). Not checked: clips with real voices beyond one, macOS,
Linux, Windows 10, and the summary with engines other than Gemini.

## 1.0.70 (2026-11-10)

- **Every subtitle sits on its see-through box, in every video.** The box used to appear only
  when tarjim judged the bottom of the picture bright, so Arabic drawn over a headline or other
  on-screen text could be unreadable.
- **The letters keep the same dark edge at every resolution.** The edge and the box's padding
  were a fixed thickness, clear at 270 lines and nearly gone at 1080; they are now a share of the
  letter size.
- **A weak video still gets sharp letters.** A small picture is enlarged before the subtitles are
  drawn, but the encoder was held to the source's tiny rate (about 200 kbps for a 1080-line
  picture). There is now a floor by picture size (about 2000 kbps at 1080 lines); a plain picture
  still spends far less.
- **A graphics-card failure no longer fails the job.** After sleep or a restart the card can
  answer "CUDA out of memory" while nearly empty. The step is tried again on the card after
  letting the models go, then on the processor, and the engine restarts itself when it is idle.
- **The one-file install finishes.** From 1.0.39 to 1.0.69 its last step stopped with an error
  after the engine had started: no desktop shortcut, no start with the computer, no page opened.
- **A dropped connection during install is tried again by itself** (three times, keeping what
  was downloaded), instead of stopping and falling back to untested library versions.
- The assistant's instructions say what to do when tarjim's tools do not appear (uv is missing).

Checked: 1142 tests; stills of the look at 270, 720 and 1080 lines; the install file run from a
GitHub ZIP into empty folders, with the connection cut mid-download. Not run: a whole video
through the new encoder floor, the processor fallback on real models, the install file's last
step itself (it writes the shortcut and the startup entry), a clean Windows, Windows 10.

## 1.0.69 (2026-11-06)

- **Libraries brought up to date** (24 of them), each run through every test and a real
  listening and translation before release. The largest step is Google's Gemini library, 2.33 to
  3.0; also Transformers 5.22, Hugging Face Hub 2.4 and Pydantic 2.14.3. None of them fixes a
  published vulnerability: there is none in tarjim's libraries.
- This release also carries 1.0.65 to 1.0.68 to everyone: their release pages had not been
  published, so automatic updates stopped at 1.0.64.

## 1.0.68 (2026-10-31)

- **Bunched-up subtitles next to a silent stretch are fixed too.** 1.0.67 re-times words the
  timing put on one instant, but it missed them when a few words squeezed just before the pile
  stood between it and the empty stretch: on a Persian clip the subtitles for 78-89 s stayed
  missing and all came at 90 s. The squeezed words now count as part of the pile, and the words
  are spread back over the whole stretch where they were said, up to the nearest word timed
  normally. A stretch fixed this way is not sent to be heard again.
- **No stray word is added when a stretch is heard again.** A listener asked about a short
  stretch sometimes hears a piece of the word next to it again (there "بگوئه." right after
  "گفت‌وگوئه."). A line of a word or two that echoes a word close by is now left out, and lines
  are compared without punctuation, the half-space or letters written more than one way.

## 1.0.67 (2026-10-31)

- **No sentence goes missing in the middle of a clip.** A cloud listener sometimes returns one
  long line that stretches over a sentence it never wrote down, and the check added in 1.0.66
  took that stretch as covered. tarjim now checks again after the words are timed: any stretch of
  speech with no word near it is found, for whatever listening engine you picked. The same engine
  hears that stretch again on its own, and a line it already wrote is not added twice; if that
  brings nothing, the words your computer heard there fill it.
- **Subtitles no longer bunch up when the timing slips.** Sometimes every word of a line was in
  the transcript but the timing put dozens of them on the same instant, so the subtitles for
  several seconds were missing and then flashed by all at once. Those words are now timed again
  inside the stretch where they were said, without losing or repeating any of them.
- Every stretch found, and what was done about it, is in the log ("coverage: words ...").

## 1.0.66 (2026-10-31)

- **Subtitles no longer stop before the speech does.** Cloud listeners sometimes leave out a
  stretch of speech, at the end of a clip most of all: on a 4-minute clip every listening pass
  stopped at 2:58 while the speaker went on to 4:00, so the subtitles simply ended. tarjim now
  checks, for whatever listening engine you picked, that every stretch of speech in the sound has
  words. A stretch left out is heard again by the same engine on its own; if that brings nothing,
  the words your computer heard there fill it. Every stretch found, and how it was filled, is in
  the log.
- **Long clips are heard in pieces of about 75 seconds**, each cut in a pause, instead of up to
  six minutes in one request, which is where listeners drifted and skipped. The size is the
  `listen_chunk_seconds` setting (0 hears the whole clip at once).
- **"Listen again"** on any finished job (and `--listen-again` on the command line) forgets what
  was heard for that video and listens to it from scratch. A hearing that still misses speech is
  no longer kept, so the next run listens again by itself instead of repeating the gap.
- **An empty, blocked or cut-off reply from any engine now says why**: the reason the service
  gave (for example finish reason MAX_TOKENS or length, a block reason, a program's exit code and
  the end of what it printed) and the model, in the log and in the error.

## 1.0.65 (2026-10-31)

- **A video open in another program no longer fails the job.** Windows refuses to replace a
  file another program holds open (a player showing the earlier result, an antivirus scan, an
  upload of it), and the job ended in "Access is denied" with the new video lost. tarjim now
  waits up to 30 seconds for the file to be let go; if it is still held, the job says the file
  is open in another program, in the person's language, instead of an unexpected error.

## 1.0.64 (2026-10-31)

- **A video on its way to the phone is no longer cut off.** The engine restarts by itself into
  new code or a new version only when nothing is running, and a job counted as finished while
  its video was still uploading to the phone. A restart cut a 78 MB upload at 31 MB and the
  video never arrived. Results being sent to a phone, and jobs the phone bot still follows, now
  keep the engine from restarting until they are done.

## 1.0.63 (2026-10-31)

- **Sharp subtitles on small videos.** Subtitles were drawn at the video's own size, so on a
  464-line download each letter had about twenty rows of pixels and looked soft once a phone or
  a TV enlarged it. A video smaller than 1080p is now enlarged to fit 1920×1080 before the
  subtitles are drawn: the layout is the same, the letters get two to five times the pixels, and
  the rate the video may spend grows with its size. A 464p clip went from 2.9 MB to 6.1 MB.

## 1.0.62 (2026-10-31)

- **The browser extension updates itself every time.** The extension reloads when the engine
  reports a newer version, but the folder it loads from was refreshed only when the engine
  started, so when tarjim's files changed while the engine ran, the extension reloaded the old
  copy, took it as done, and stayed on the old version. The engine now brings that folder up to
  date before it reports the version, and a reload that still found old files is tried again
  after an hour.

## 1.0.61 (2026-10-31)

- **Numbers are timed like words.** The word aligner hears letters only, so a line's digits
  could not be placed: on a Russian countdown ("3 seconds, 2, 1, 0!") "2" stayed on screen for
  six seconds and "1, 0!" was glued to the next sentence. Numbers are now spelled out in the
  language that was heard before timing ("4 000" as one number), and any word that still cannot
  be placed shares the gap with its neighbours instead of taking all of it. num2words, already
  used by dubbing, is now installed with tarjim itself.

## 1.0.60 (2026-10-31)

- **Installing Claude Code from tarjim works with npm 12.** npm 12 no longer runs a package's
  install script unless it is named, and Claude Code's script is what fetches its program, so
  an install finished but `claude` said its program was not installed. tarjim now names the
  program it installs when it runs npm (older npm ignores the option).

## 1.0.59 (2026-10-31)

- **Subtitles no longer stop before the video ends.** On an Obama rally clip the subtitles ended
  at 1:36 while he spoke for another 30 seconds: one listening pass heard his whole speech, two
  stopped before it, and the vote, which keeps only what two passes heard, dropped it. Listeners
  leave words out far more often than they invent them, so tarjim now keeps the hearing that the
  audio itself backs most, checked against what it heard on the computer.
- pyasn1 0.6.5, for four security advisories published today against 0.6.4.

## 1.0.58 (2026-10-31)

- **No more videos that look untranslated.** On a 2-minute Marco Rubio speech every subtitle
  flashed for a few hundredths of a second at 1:05: one of the three listening passes returned
  the whole speech as a single line, and the vote built its timing from it. A pass no one could
  have spoken (a line over a minute, or faster than speech) is now left out of the vote, and if
  the final timing is still faster than anyone talks, tarjim uses the timing it heard on the
  computer itself. A broken timing kept from an older run is made again on Try again.

## 1.0.57 (2026-10-30)

- **Subtitles stay in one place on news clips.** On a Fox News clip the subtitle hopped between
  the bottom, a little higher, and the top of the picture, because the words on the wall behind
  the speaker were taken for text burned into the video. Now a video whose subtitle already sits
  above its own steady bar keeps that place for every line; elsewhere a line moves only for text
  that stays at the same rows, never jumps to the top on its own, and lines moved one after
  another share one height.
- **The phone bot's Saudi and standard Arabic buttons no longer swap places.** The last choice
  used to move to the top, so pressing the same place gave the other style; Saudi is now always
  first and standard second, with a tick on the last one used.

## 1.0.56 (2026-10-30)

- **A dubbed voice no longer falls silent while the speaker is still talking.** The voice read
  the subtitle, which is shortened for reading, so a line often lasted a third of the time the
  speaker talked: on a Bassem Youssef interview the dub was silent for up to 2.75 seconds at a
  time while his lips still moved. tarjim now tells the voice script how long each speaker
  talks and asks for about as many words as fill it, everything the speaker said rather than
  the shortened subtitle.

## 1.0.55 (2026-10-30)

- **Subtitles no longer lag one line behind the speaker.** On a U.S. Central Command statement the
  translation model put half of the first line's meaning into the second line, and every line
  after it then showed what had just been said. tarjim now tells the model to shorten a line
  rather than carry it over, notices when the translations have slid down the lines (by how
  their lengths follow the English, checked on the whole answer and on every 12 lines), asks
  once more, and keeps the better answer.

## 1.0.54 (2026-10-29)

- **A subtitle no longer covers text the video shows for a few seconds.** An editor's note, a
  name caption or a slide that appears for a moment used to be missed, and the subtitle was drawn
  over it. Now tarjim reads every key frame of the video and lifts just the lines said while such
  text shows (to the top when there is no room above it); every other line stays in the video's
  one place. An hour of video takes seconds to look at, and looking never fails a job.

## 1.0.53 (2026-10-29)

- **Cancelling a dub stops the paid voices at once.** ElevenLabs, Fish Audio and the other
  ready voices kept being asked for every remaining line after a cancel; now no new line is sent.

## 1.0.52 (2026-10-29)

A full review of tarjim, prompted by a clip whose last seconds had no subtitles.

- **Subtitles stay on time to the very end.** The cloud listener's times could drift up to
  11 seconds on longer clips, leaving the end without subtitles; they are now corrected from what
  the computer itself heard before timing.
- **Each speaker has a colour.** The main speaker stays white; the next ones are yellow, cyan
  and green. A reply said over someone else's sentence now shows at its own moment, and an
  exchange keeps its order even when the model swaps the lines.
- **Arabic lines with English words read in the right order**, long lines wrap instead of
  leaving the frame, and the outline is softer.
- **tarjim keeps running.** After sign-in it is started again whenever it stops, a second copy
  can no longer run beside it, a request made during an update or before a shutdown is not lost,
  and the browser extension starts tarjim by itself when it is off.
- **Translation is sturdier.** Subscription programs (Codex, Grok, Antigravity) can no longer
  hang a job; one failed batch is retried instead of discarding the work; a backup engine only
  fills what is missing; local engines get smaller batches and more time.
- **Video and sound.** Phone videos filmed upright, audio that starts late, 10-bit sources,
  non-standard audio, dubs shorter than the video, and long videos' voice separation are all
  handled; a cancelled or failed run no longer leaves a broken file or deletes a good one.
- **Page, extension and phone bot.** The bot checks a request before downloading and never
  blocks while fetching; the page says when tarjim is off; the extension finds TikTok and
  Facebook feed videos, explains refusals and asks before cancelling.
- Chinese, Japanese and Thai are timed by character, sounds-only and music-only clips no longer
  fail, and audio files can be dubbed.

## 1.0.51 (2026-10-28)

- **No code to connect the browser extension.** When the tarjim extension asks to connect, tarjim's
  page now shows only Allow and Deny: press Allow if you asked from tarjim's extension, Deny if
  not. The 4 digits are gone from the extension and the page, in the 14 languages.

## 1.0.50 (2026-10-28)

- **The extension's connection request says where its code is.** When the tarjim browser extension
  asks to connect, the page now says to click the extension's icon at the top of the browser,
  where its 4 digits show, to type them and press Allow, and to press Deny if you did not ask for
  it. Before, it only said "type the code", without saying where to find it. In the 14 languages.

## 1.0.49 (2026-10-27)

- **No console window after an update.** When tarjim restarted itself to use new code, Windows
  could open a terminal window titled `pythonw.exe` and leave it open while tarjim ran. The new
  engine now gets a console that is never shown. If a window like that is open now, you can close
  it once this version is in: tarjim starts again without it.

## 1.0.48 (2026-10-27)

- **Gemini works with a Vertex AI key.** A Vertex AI key (it starts with `AQ.`) reaches the same
  Gemini models billed to your Google Cloud project, without the free key's daily limit per model.
  Paste it in the Gemini key field on tarjim's page, or keep it in the `VERTEX_API_KEY`
  environment variable; tarjim finds a variable set in Windows' settings without a restart. When
  tarjim has both kinds, translation and listening use the Vertex key. Gemini voices for dubbing
  still need a Gemini API key from AI Studio, because Vertex AI does not offer them.

## 1.0.47 (2026-10-27)

- **A Gemini failure names every model and why.** When a free key had used up its day on the
  newer models (Gemini 3.8 Flash down to 3.5) and the last one left was busy, the error listed only
  that last model, four times, so it looked as if tarjim had chosen it over 3.8. Now it lists each
  model once with its reason ("daily quota used up" or Google's code), and the page says the free
  quota is used up, with what to do: add a paid key in Settings, come back tomorrow, or use local
  mode. Gemini 3.8 Flash stays the first model asked, and the model picked in Settings goes before
  it.

## 1.0.46 (2026-10-27)

- **Updates take effect again.** tarjim downloaded new versions but could keep running the old
  one: when it restarted to use the update, it found its own log file held shut by the program
  that had started it, gave up, and stayed on the old code, so the browser extension stayed old
  too. The restart now writes to a second log beside the first (`server-restart.log`) and goes
  ahead. If your tarjim is stuck on an older version, close it and open it once; after that,
  updates restart it by themselves. Then press Reload on tarjim in Chrome's extensions page.

## 1.0.45 (2026-10-27)

- **The translator next to Translate only offers what works.** A local AI program without a model,
  or a provider without its key, is no longer offered or saved, so a job no longer fails later at
  the translation step. When the saved translator stops working, the line above Translate says
  "not working now" and the list asks you to pick another. If the list cannot load, it says so and
  offers Try again, instead of "Couldn't save that".
- **Dubbing voices that need a key you have not added are marked** and cannot be picked, instead
  of being swapped quietly for the voice on your computer. A dub into a language the voices on your
  computer do not speak is refused when you press Translate, not at the end of the work.
- **Sending says what went wrong:** a file over 8 GB, tarjim not running, a bad link, or a voice
  that needs its key. A chosen file has a Remove button, typing a link sets the file aside, and a
  file dropped anywhere on the page is taken instead of being opened by the browser.
- **Recent translations stay after a restart of the computer.** Cancel asks once before deleting
  the work done so far. Play, Show in folder, Pause, Cancel and Try again say why when they could
  not act (a file that was moved, for example), and the list no longer waits for the voice
  services to answer.
- **Smaller fixes:** failure reasons keep their line breaks; a subtitle file's button reads "Open
  subtitles"; the page remembers your last language, output and voice; the page language menu is
  named in your language; and stage names no longer get cut on a phone.

## 1.0.44 (2026-10-27)

- **The extension says where AI keys go.** Under the translator in the popup, a line now says that
  Gemini and other AI keys are added on tarjim's page, with "Add a key" opening the page right on
  its key settings (`#connect`, the "API key" tab). Settings in the popup has the same button.
- **A failed press says why, on that video.** Play, Show in folder, Pause, Cancel, Try again and
  Remove used to show "tarjim is not running" for any failure, or nothing at all, and Remove said
  "removed" even when it was not. Each now says what happened under its own video.
- **A translation tarjim refuses says why**, for example a file over 8 GB (now caught before it
  uploads) or a link that is not a video link.
- **Key and quota messages no longer blame Gemini** when another provider is used; they say the
  same as tarjim's page in every language, and checking a Fish key no longer says "with Google".
  Saving the settings with no key typed no longer says it is checking one.
- **Voices that need a key you have not saved** are marked "needs a key" in the popup and cannot be
  picked, with a link to add the key; the right-click menu leaves them out until the key is saved.
  A Gemini key kept only in `GEMINI_API_KEY` counts here too.
- **"Connect automatically" keeps the popup open.** tarjim's page opens behind it, and the code also
  stays in a notification until the request is answered. An expired request or a tarjim that stops
  answering is now said as such, not as "denied".
- **Smaller fixes in the popup:** the settings summary says when it could not be read instead of
  "Loading…" forever; "Try again" and "I finished" say so when nothing changed; Arabic calls the
  program ترجم throughout; manual pairing with the security token sits under its own heading, and
  the `tarjim-serve` command is no longer shown on Windows.

## 1.0.43 (2026-10-27)

- **A Gemini key can be saved again.** Since an update of Google's library, checking a Gemini key
  failed every time, and the page said the provider refused it, even for a good paid key. The
  check works again, and it now says "refused" only when Google refuses the key; when Google could
  not be reached or a limit was hit, it says so instead.
- **The big Save button saves the key you typed.** A key pasted without pressing "Check and save"
  was dropped while the page said "saved". Now it is checked and saved first.
- **The key you save on tarjim's page is the one tarjim uses**, also when an older key sits in the
  `GEMINI_API_KEY` environment variable (left by Gemini CLI, for example). A key only in that
  variable now shows as set. If you had been relying on that variable, save the key on the page.
- **Clearer key screens.** The key field says how to replace a saved key, the model list says it
  appears after the key is saved, and the words under the listening choice match the one picked.
  "Use the AI you pay for" now offers "Use my key" right away, since a Gemini key is not a
  subscription, and the Gemini key option reads "API key, free or paid".

## 1.0.42 (2026-10-26)

- **Translating with Gemini takes seconds again, in every language.** A one-minute clip into Saudi
  Arabic could take 8 to 13 minutes. Gemini translates with the clip's sound beside the text, and
  with sound it kept its long default thinking, which sometimes ran to its ceiling (200 seconds
  for 17 lines, in Arabic or English alike), while tarjim waited up to 4 minutes for each model
  and asked the same stuck model again. Translation now thinks briefly (the same lines take about
  3 seconds), gives up on a model sooner for short clips, and a model that kept a job waiting is
  asked last for the next 20 minutes. Listening is unchanged.

## 1.0.41 (2026-10-26)

- **The chat connection keeps working when tarjim moves to a newer Python.** A copy run from
  source removed its old environment as soon as tarjim ran on the new one, while the chat
  connections Claude had started still ran from the old one, so their tools could no longer reach
  tarjim. The old environment now stays until nothing runs from it. If tarjim's tools in Claude
  answer with an error after the move to 1.0.40, restart the Claude app once.

## 1.0.40 (2026-10-26)

- **tarjim runs on Python 3.12, and its libraries take their newest versions:** numpy 2.5.4,
  scipy 1.18.1, librosa 1.0.0 and networkx 3.7, which needed Python 3.12. The update moves your
  copy by itself: an installed copy is set up again on Python 3.12, and a copy run from source
  gets a new environment on it, with the old one kept until tarjim runs on the new one. It
  downloads the libraries again (about 3 GB with PyTorch for a graphics card) the first time.
  Intel Macs stay on numpy 1.26 and PyTorch 2.2, the last versions made for them.

## 1.0.39 (2026-10-26)

- **Updates can move tarjim onto a newer Python.** A release now says which Python it runs on, and
  the update installs it there: the installed copy is set up on that Python, and a copy run from
  source gets a new environment on it, with the old one kept beside it until tarjim runs on the
  new one (and put back if the new one cannot be made). Nothing moves yet: this release still runs
  on Python 3.11. It prepares the next one, which moves to 3.12 so numpy, scipy, librosa and
  networkx can take their newest versions.

## 1.0.38 (2026-10-26)

- **A copy run from source updates itself.** It used to say "updated with git" and wait. Now it
  updates like an installed copy: with automatic updates on, while nothing runs (or with Update
  now), tarjim closes, moves the clone forward to the new release, installs the libraries tested
  with it, and starts again. A clone with commits of its own is never merged: it is left as it is
  and the page says the update failed. If the libraries cannot be installed, the code goes back
  to where it was.
- **Four libraries move to their newest versions:** importlib-metadata 10.1.0, multidict 7.2.1,
  starlette 1.10.0 and sse-starlette 3.6.0. The others with newer releases wait for a reason:
  numpy 2.5, scipy 1.18, librosa 1.0 and networkx 3.7 need Python 3.12 or later, and tarjim runs
  on 3.11; mpmath 1.4 and tenacity 9.2 are held by other libraries. None of the versions tarjim
  uses has a known vulnerability.

## 1.0.37 (2026-10-24)

- **The automatic checks on Linux pass again.** Since 1.0.35 the type check stopped at the Windows
  registry lookup for the desktop's folder, so the tests never ran on Linux. The lookup now runs
  on Windows only, and one test that read the names of programs tarjim had started no longer
  fails when one of them ends while it reads. Nothing changes in how tarjim works.

## 1.0.36 (2026-10-24)

- **You pick the quality a link downloads in.** tarjim used to download 1080p or less by itself.
  Now a link shows the qualities it really offers (2160p, 1440p, 1080p, 720p and so on), each with
  its approximate size, before anything downloads, and downloads exactly the one you pick with its
  sound. 1080p, or the nearest below it, is picked each time unless you pick another; "sound only"
  is offered when you want a subtitle file; a quality past the 8 GB limit cannot be picked. It
  works on tarjim's page, in the extension (the right-click menu now opens its window on the
  link, so you pick there), from chat (your AI shows the qualities and asks before it starts) and
  in the phone bot (buttons after the kind of result). A playlist link says so before you start.
- **Burned subtitles keep the video's quality.** Most videos from YouTube and other sites are AV1
  or VP9, which need about half as many bits as the H.264 tarjim writes, and the burned video was
  held to the source's own rate, so it came out softer. The limit now allows for the source's
  codec: on a 1080p AV1 clip the burned video went from 0.9936 to 0.9970 similarity to the
  source, at 5.0 MB instead of 3.1 for 20 seconds.

## 1.0.35 (2026-10-24)

- **The tarjim shortcut starts tarjim when it has stopped.** The shortcut on the desktop only
  opened tarjim's page, which could not load once the engine had stopped, and the extension then
  asked for a terminal command. Now the shortcut, on the desktop and in the Start menu, starts
  tarjim without a window when it is not running and then opens its page (about four seconds);
  when it is running, the page opens at once. The extension says to double-click it. The plain
  link an earlier version put on the desktop is replaced by itself the next time tarjim starts.

## 1.0.34 (2026-10-24)

- **tarjim starts with your computer more reliably, and says why when it cannot.** If the engine
  started at sign-in is gone a minute later, tarjim starts it once more. Every start and stop is
  now written with its time to `~/.tarjim/server.log`, including an error that used to vanish
  before the engine had opened its log, so a failed start explains itself.

## 1.0.33 (2026-10-23)

- **Local listening is more accurate, faster, and free of known vulnerabilities.** It now runs on
  Qwen's own Transformers models (Qwen3-ASR-1.7B-hf and its aligner) instead of the qwen-asr
  package, which held transformers on an old version with six known advisories. Measured on the
  same speech: Arabic word errors fell from 14.9% to 6.0%, English from 4.0% to 2.9%, 10–20%
  faster on a graphics card, and 2–3 GB of memory instead of 5 while it works. Your current
  models keep working; the new ones download in the background while tarjim is idle, and the old
  ones are removed once the new ones are verified. A full vulnerability check of every library
  now finds nothing.
- **Burned subtitles and the phone copy work on every computer.** tarjim's own ffmpeg has no x264,
  so without an NVIDIA card both failed. tarjim now tries Intel and AMD encoders, x264, then
  OpenH264 and Windows' own encoder.
- **Libraries at their newest tested versions:** transformers 5.20, huggingface-hub 2.3,
  certifi 2026.10.23 and the rest; qwen-asr, gradio and their dependencies are gone.

## 1.0.32 (2026-10-23)

- **tarjim keeps the programs it brings up to date by itself.** On Windows, for people who did
  not have them, tarjim installs its own Node.js (for Codex and Copilot) and its own ffmpeg; it
  installed them once and never again, so security releases never reached those people. Now,
  once a day while nothing is running, each is checked against its maker's latest release,
  verified against the published checksum (a mismatch is refused), put in place beside the old
  one, and the old one kept until the new one works. The Codex and Copilot installed with that
  Node.js move with it. A Node.js or ffmpeg you installed yourself is never touched.
- **Python 3.11 under tarjim stays current too.** When a newer 3.11 security release is out,
  tarjim's environment is rebuilt on it once, while nothing is running.
- **20 libraries moved to their newest tested versions**, among them google-genai 2.33,
  websockets 17 and python-dateutil 3, checked with real listening, burning, own-voice dubbing
  and a Gemini translation.
- **Saving settings no longer fails when the settings file is on another drive.**

## 1.0.31 (2026-10-22)

- **The phone bot asks Saudi or standard Arabic.** After you choose what to make of a link or a
  video, an Arabic translation asks one more question on the same message: Saudi or standard. The
  style you chose last is first and marked, one tap away. Other languages start right away.
- **25 known library vulnerabilities closed.** pillow 13.0.0 and certifi 2026.10.19, tested with
  this release (local listening gave the same words on a real clip).

## 1.0.30 (2026-10-19)

- **Subtitles move clear of text already in the video.** When a clip already has words burned
  in (the creator's own captions, a channel name, a news ticker), tarjim's subtitle used to land
  right on top of them. tarjim now looks at a few frames first and raises its subtitle above that
  text, or moves it to the top when there is no room; with nothing in the way it stays where it
  was. It takes under a second on most computers and never holds a translation up.
- **Videos carry tarjim's mark.** The logo with @Cut_Code, small and half-see-through: bottom
  left on wide videos, top left on tall ones (where TikTok and Reels put their own text at the
  bottom), always clear of the subtitles. Settings turns it off. Subtitle files carry no mark.
- **No black window when tarjim updates itself** on Windows.

## 1.0.29 (2026-10-17)

- **Right-click "translate" works while tarjim restarts.** tarjim restarts by itself for a few
  seconds after an update; a translation asked for in that moment, from the right-click menu,
  the extension's window or a job kept while pairing, now waits for it instead of saying tarjim
  is off.
- **A translation cancelled while it was still waiting shows as cancelled at once**, and can be
  removed from the list right away.

## 1.0.28 (2026-10-15)

- **Antigravity translates in seconds and no longer stops with "no output produced".** Its
  heavier models (Medium, High) took minutes for the same translation and sometimes reached for a
  terminal command, which Antigravity refuses without asking, and then answered nothing.
  Translation now uses the light variant of the model you chose and is told to answer directly
  without any tool. Measured on the same clip: High failed after 209 seconds before, 20 seconds
  now, with the same Saudi translation.

## 1.0.27 (2026-10-15)

- **Remove a translation from the list.** A finished, failed or cancelled translation has a
  "Remove from list" button, on the page and in the extension. The video and subtitle files stay
  in your folder; a finished one asks once before it goes.
- **Change the translating AI and its model without redoing setup.** A short line above
  Translate shows which AI and model translate ("Translating with Gemini · 3.8 Flash"). Change
  opens a list of the AIs that are ready now and that AI's text models; the choice is saved at
  once and the next translation uses it. On the page and in the extension.

## 1.0.26 (2026-10-15)

- **Translation by Gemini key takes seconds again, not minutes.** When Google's busiest models
  were under load, Google's own library retried them in silence for minutes; now a busy model
  gives way to the next one at once, and one that has not answered in 90 seconds is left for the
  rest of the job. The model you pick is now really used (before, a fixed list was), and Gemini 3
  translates with short thinking. Measured on the same clip: 3 to 4 minutes before, 14 seconds now.
- **The Gemini model list shows text models only.** Music, image, video, robotics and agent
  models are no longer offered for translation.
- **Grok no longer stops with "max turns reached".** It gets three turns instead of one.
- **Antigravity tries a translation again** when Google drops its answer halfway.
- **The setup plan opens quickly.** About 2.5 seconds the first time and at once after that
  (5 to 6 seconds every time before).
- **No more "cannot import name" after an update from source.** A running tarjim keeps the code
  it started with, and when its files change it restarts into the new code by itself once no job
  is running; your job list is kept.

## 1.0.25 (2026-10-15)

- **One library vulnerability closed, the rest disclosed and blocked.** accelerate now installs at
  1.15.0, past a known path-traversal issue (checked by listening to real Arabic and English
  speech: the same words and timings as before). Six known issues in transformers cannot be
  closed yet: the local listening library (qwen-asr) only works with the affected version. tarjim
  now blocks the ways they could be reached: every model downloads and loads from one fixed,
  checked version, as settings and safetensors files only, never code; the voice-separation and
  vowel-mark models are checked before use. Settings shows the issues that still apply to your
  copy, with the reason; the notice disappears by itself when an update brings the fix, which a
  weekly check watches for. Details in SECURITY.md.
- **Own-voice dubbing works on a new computer.** A fresh install lacked torchaudio, which the
  voice model needs.
- **tarjim installs on a Mac.** The vowel-mark model has no Mac build and stopped the whole
  install; on a Mac the voice now gets the text without vowel marks.

## 1.0.24 (2026-10-15)

- **yt-dlp, the downloader, keeps itself current.** Sites change every few weeks and an old
  downloader stops working. With automatic updates on, tarjim asks once a day for the latest
  yt-dlp and installs it while nothing is downloading; the next download uses it, with no
  restart. A failed try keeps the old one and is tried again the next day.
- **Every other library is installed at the versions tested with the release.** Each update
  rebuilt tarjim's environment with the newest version of every library that day, untested.
  Now the release carries the list of tested versions and the install follows it. An existing
  install is brought onto them once, by itself, a minute after this version starts (when no job
  is running). A weekly check on GitHub tries the newest versions against tarjim's tests and
  known vulnerabilities before they reach anyone.

## 1.0.23 (2026-10-15)

- **Cancel stops a job at once, and the next one starts.** Cancel only took effect between steps,
  so a download handed to ffmpeg, a burn, or an AI program working on a translation kept running
  after the button was pressed, its partial file kept growing, and the next job waited. Now
  cancel stops every program the job started, the next job starts within about two seconds, and
  what the cancelled job left half-done is deleted (a fully received file stays for Retry).
  Two heavy local models are never loaded at once, even right after a cancel. Pause now also
  holds ffmpeg while it works on a file on this computer. Checked by hand on Windows.

## 1.0.22 (2026-10-15)

- **One size limit for the whole download.** A link's 8 GB limit now covers all of its pieces
  together (a video and its sound were each allowed 8 GB), and it also holds when the download is
  handed to ffmpeg, which before had no limit at all. Found by checking the previous release
  once more.

## 1.0.21 (2026-10-14)

- **Security hardening after a full scan.** A complete security scan of tarjim, run offline the way
  Anthropic's OSS Scanner works, found eight problems; all are fixed, each guarded by tests:
  pairing a browser extension now needs the code that extension shows, typed on tarjim's page;
  tarjim starts itself so a folder named `tarjim` in the open project can never stand in for it;
  Codex and Grok translate with every tool switched off; a file is opened by ffmpeg as itself
  only, so a playlist named like a video, a network-share path or a Windows device name is
  refused; a file's length is the sound it really holds, at most six hours, and cancel works
  while listening; a link to a list of videos is refused before anything is downloaded; and work
  for a file translated from a chat is kept under tarjim's own folder and cleared weekly.

## 1.0.20 (2026-10-13)

- **An account the AI company refuses is now named as that.** When a subscription answers that
  the account is not eligible or must be verified first (Google Antigravity does this for some
  accounts), tarjim said "an unexpected error". It now says the company refused the account,
  that this is not on tarjim's side, and what to do: finish the company's verification, or
  choose another AI. The company's own words still appear under it. On the page, in the
  extension and in the phone bot, in the 14 languages.

## 1.0.19 (2026-10-12)

- **A program you install after tarjim started is now found.** tarjim runs in the background and
  kept looking for Claude Code, Codex, Node.js and the others on the PATH it was started with, so
  a program installed afterwards was reported as missing until the computer restarted. It now
  also reads the computer's current PATH from Windows on every look, and npm's own folder.
- **A download that stops in setup now says why.** The screen showed only "stopped, check the
  internet"; it now shows the downloader's own error for each part (no connection, time-out,
  disk full). A dropped download is also tried again by itself up to four times before it is
  reported, and it continues where it stopped.
- **Downloads no longer fail with "Access is denied" on the model folder.** On a computer where
  the shared model folder (`.cache\huggingface` in the user folder) cannot be written, which is
  what stopped a new person's setup, tarjim now keeps its models in its own folder
  (`.tarjim\models`) and remembers it. Where the shared folder works nothing changes.
- Shown on this computer: started with a PATH that had none of them, the old lookup found
  nothing and the new one found Claude Code, Codex, Grok and npm. Not tested on another computer.

## 1.0.18 (2026-10-12)

- **Choose any subscription in setup, installed or not.** The setup plan now lists every
  subscription (Gemini through Antigravity, Claude, ChatGPT, Grok, Copilot). When the program of
  the one you choose is not on the computer, the same screen installs it and then signs you in;
  nothing is typed in a terminal. Before, a subscription whose program was missing was not
  offered at all, so a person with nothing installed saw only the key choices.
- ChatGPT and Copilot no longer send you to install Node.js: on Windows tarjim downloads the
  official portable Node.js (about 38 MB) into its own folder and installs the program beside
  it. Nothing else on the computer changes.
- A failed install now shows what the installer itself said, and can be tried again. An installer
  that ends without leaving its program behind counts as failed instead of waiting ten minutes.
- When both a program and a key are still needed, both are shown, not only the key.
- Tested on Windows 11 as a person with no AI program and no Node.js, from the setup screen:
  Gemini (Antigravity), Claude, Grok and ChatGPT were each installed and found. Sign-in was then
  offered for Claude and Grok; for Gemini and ChatGPT it could not be tested here, because the
  test shared this computer's saved sign-in. Copilot, Windows 10, macOS and Linux were not tested.

## 1.0.17 (2026-10-12)

- **Install with one file.** Download tarjim from GitHub, unzip it and double-click `install`:
  it installs everything, starts tarjim in the background with no window, makes it start with the
  computer, puts a shortcut on the desktop and opens the page where setup continues. Nothing has
  to be installed first, and no terminal is needed. Before, installing meant typing commands, and
  the engine ran in a console window that had to stay open.
- The README now says what the install downloads (about 4 GB), how much each part is and why it
  is there, and what the setup page downloads afterwards for each choice.
- Tested by running the file where the installer tool was missing: it installed it, installed
  tarjim and started the engine. Not tested on Windows 10 by us.

## 1.0.16 (2026-10-11)

- **A Gemini subscription can now listen.** If you are signed in to Google's Antigravity, pick
  "Gemini (Google Antigravity)" under listening: your plan hears the speech, with no API key and
  without downloading the listening model (about 6 GB) or needing a graphics card. The timing of
  every word is still worked out on your computer. The audio of each clip is sent to Google, as
  with a Gemini key. On a computer without a strong graphics card, setup now suggests it when you
  are signed in.
- Measured before release: six minutes of English and Arabic speech heard to the last second in
  48 seconds; a 94-second clip with seven speakers through tarjim's full listening path (three
  passes and the vote) in 16 to 95 seconds depending on how busy Google's service was.
- Claude, ChatGPT (Codex) and Grok subscriptions were tested with the same audio file and cannot
  take audio, so they stay translation only.
- When listening passes agree on the words but place them seconds apart, the vote no longer drops
  whole lines: the fullest pass is kept. This applies to every cloud listener.

## 1.0.15 (2026-10-10)

Security fixes from a full read of the code against tarjim's threat model. Update when you can.

- **A saved key no longer follows a changed address.** Changing the custom API address, or the
  address or service of a linked voice, now clears the key saved for the old one, so you type it
  again on tarjim's page. Before, an assistant steered by text it had read could point the
  address at another server and the next request would have carried your key there.
- **Pairing shows a number.** When a browser extension asks to connect, the extension and
  tarjim's page now show the same four-digit number; allow the request only when they match.
  Asking again replaces the earlier request instead of queueing behind it, so another extension
  can no longer leave a request waiting for your click.
- **No link can start a job.** The old `/translate?url=...` address is removed; work starts only
  from the page, the extension, a chat tool or the phone bot.
- **Files on this computer only.** A job from a file path refuses network shares, so opening a
  path can no longer make Windows sign in to someone else's server.
- **Local AI programs are looked for where programs are installed**, not through the whole home
  folder, so a file that merely has the right name in Downloads is never started.
- **Downloads have an end.** A link download stops at 8 GB, refuses live broadcasts, and Cancel
  now stops it while it is running.
- **Subtitle files carry text only.** Drawing and styling commands (`{\...}` and `<...>` tags)
  from a model's answer are removed from `.srt` files, as they already were from burned
  subtitles.
- Dubbing refuses soundtracks longer than six hours instead of running out of memory.
- File names from Telegram follow the same rules as uploads; only `http` and `https` links are
  taken from a message.
- Errors shown by the connection test and by tool downloads pass through the same masking as job
  errors.
- The extension no longer sends addresses inside your home network (private ranges, `.local`)
  to tarjim, including the post link it finds around a video.

Known and not fixed in this release: updates and tool downloads are fetched over HTTPS from
their publishers but not checked against a pinned hash; the Codex, Copilot and Antigravity
programs are run in an empty folder with their sandbox on, but their own tools are not yet
switched off the way Claude's and Grok's are.

## 1.0.14 (2026-10-09)

- The phone bot now shows a progress bar with the megabytes on every transfer, not only on large
  videos: a small video coming in, the result going back to your phone, and a link (YouTube, X
  and the rest) being downloaded on your computer, where the bar sits on its line of the
  checklist.
- To tell how far an upload is, the result is now sent as it is read from disk instead of being
  built whole in memory first, so a 50 MB result no longer takes 50 MB of memory to send.
- A job's state now carries how many bytes of its download have arrived, for anything that
  shows jobs.

## 1.0.13 (2026-10-09)

- **Large videos through the phone bot, up to 2 GB.** Telegram lets a bot take only 20 MB and
  return 50 MB. With an app id and hash that you create once for free at my.telegram.org and save
  in tarjim's phone settings, the bot takes videos up to 2 GB and returns the result whole, with
  no smaller phone copy. Tried on a real 48 MB video: taken, subtitled and returned.
- While a large video downloads or uploads, the bot's message shows a bar and the megabytes so far.
- A video over 20 MB with large videos off is answered with how to turn them on, not "send a
  link instead".
- **A burned video is no longer two to three times the size of its source.** The result may now
  spend 15% more than the source did and no more. Measured on the same clip: 127 MB before,
  52 MB now, from a 48 MB source, and the two results look the same (SSIM 0.989).
- The app hash and the bot's sign-in are kept in the system vault like the keys; no chat tool
  can read or set them.

## 1.0.12 (2026-10-09)

- An assistant in chat (Claude, Claude Code, Codex) can now change every setting the page can:
  scan the computer and apply the suggested setup, install a subscription's program, start or find
  the AI programs on the computer, choose the dubbing voice service, set the phone bot's language
  and result, turn starting with the computer and automatic updates on or off, check that the
  setup works, and update tarjim. Before, it could change the engines, the tools and the glossary
  only.
- Keys and bot tokens are still never taken in chat: no tool accepts one, a test keeps it that
  way, and the assistant opens tarjim's page for you to type them. Allowing a browser extension
  to pair also stays with you.
- A computer whose graphics card has less than 8 GB is no longer advised to listen on the
  computer (the listening model needs about that much); Gemini is suggested and the reason is
  shown. Before, any graphics card was enough for that advice.

## 1.0.11 (2026-10-09)

- The voice services you can link for dubbing are now listed by name, each with a link to get its
  key: **Google Gemini**, **ElevenLabs**, **Fish Audio**, **OpenAI**, **Groq**, **OpenRouter** and
  **Together AI**, plus "another voice service" for any address in OpenAI's speech format. In
  1.0.10 the list had only ElevenLabs and the open address.
- A named service brings its own model and voices for the language you dub into, so there is
  nothing to type but the key. Groq brings its Saudi Arabic voices (Abdullah, Noura, Fahad, Lulwa,
  Sultan, Aisha) and its English ones; a long line is sent in parts because Groq takes 200
  characters at a time.
- A service that has no voice for the language says so instead of speaking it badly (Groq speaks
  Arabic and English, Together AI's listed model English).
- Not tested with real keys: each named service's address was checked only as far as it refusing
  a made-up key. Not added because their own documentation could not be confirmed: xAI's Grok
  voices, Mistral's Voxtral, MiniMax and Deepgram; Voxtral and others can be reached through
  OpenRouter by typing the model name.

## 1.0.10 (2026-10-09)

- Dubbing is no longer limited to the voices tarjim came with. Link a voice service with your own
  key: **ElevenLabs** (ready voices from your library, a different one per speaker, or each
  speaker's own voice cloned for the job and deleted from ElevenLabs when it ends), or **any
  service that speaks OpenAI's speech format** (you give its address, key, model and voice names).
- A new "Dubbing voice" step in setup and Settings, and a line in the setup plan. The linked
  voices appear in the voice list of the page and the extension, and as buttons in the phone bot,
  once the key is saved.
- A linked voice is used as it is or not at all: without its key the job says so, and it is never
  swapped for another service.
- Not tested with a real key: ElevenLabs and the open speech format were built from their API
  references and checked against ElevenLabs only as far as a refused key goes. If you use one,
  please report what you see.
- Gemini's subscription (through Antigravity) translates but cannot dub: that program answers in
  text only, so Gemini's natural voices still need a Gemini API key.

## 1.0.9 (2026-10-09)

- Gemini through Antigravity is now verified with a signed-in Google account: the page lists the
  account's own models by name (Gemini 3.8 Flash, Gemini 3.1 Pro and the rest), and a translation
  comes back through the subscription with no API key. In 1.0.8 the model list came out empty.
- The lightest Gemini model is suggested (about 10 s for six lines; the "high" one took 43 s for
  two), and the slow plan mode is no longer used.

## 1.0.8 (2026-10-09)

- A Google account's Gemini (Google AI Pro, Ultra, or the free allowance) is offered through
  Google's Antigravity CLI: tarjim installs it from the page, asks `agy models` for the models
  your account has, and runs it in plan mode with a sandbox. Google stopped serving personal
  accounts through Gemini CLI on 2026-06-18, so that program is not offered. Not verified yet with
  a signed-in account: the model list and a full translation.
- Any API key works without picking a model first: the model the provider's own list suggests is
  used and remembered.
- An API that refuses a temperature or a reply format (some reasoning models, some local servers)
  is asked again without them, and a reply that wraps its JSON in a sentence is still read.
- Claude: Haiku 5.5 is listed with the newest models, and the API default is Sonnet 5.5.
- An Anthropic API reply with no answer is a failure, not an empty translation.

## 1.0.7 (2026-10-09)

- A voice on your computer is never replaced by a cloud voice. Before, dubbing "in the speaker's
  own voice" into a language that voice does not speak (Urdu, Persian) sent the text to
  Microsoft's voices without saying so; now dubbing stops and says the language has no voice.
- When a natural (Gemini) voice fails and no voice is installed on the computer, you see why the
  natural voice failed, not a missing-module error.
- A Fish Audio dub where every line failed is a failure, not a video with background only, and a
  temporary voice uploaded to Fish is always deleted.
- A rejected Gemini key stops at once and is named as a key problem (before: 18 attempts and
  "all models failed"). An empty answer from listening is a failure instead of being kept.
- A video with no sound says so. An audio file with cover art is no longer treated as a video.
- Work kept beside a video is not reused for a different file with the same name.
- Pause and cancel take effect between dubbing steps; ffmpeg can no longer hang a job forever.
- A second dubbing job no longer holds two large models on the graphics card at once.
- The extracted audio (about 115 MB per hour) is deleted once the transcript is saved.
- Grok Build can be installed from the page (the button was never offered).
- README and SECURITY say plainly where keys are kept without a system vault, what is downloaded
  on the first dub, and what the local page does not protect against.

## 1.0.6 (2026-10-09)

- The page's cookie no longer carries the engine's token. It carries a value made from it that
  works only for requests the browser marks as coming from tarjim's own page, so a page served
  from another local port can no longer start jobs, and another program that reads the cookie
  cannot use it as the token.
- A program on a network share, or given without its full path, is never accepted as a local AI
  program to start.
- A failed job shows only the masked reason: anything that looks like a key, and the home folder,
  no longer reach the extension, the chat tools or the job list.
- Settings are not lost when the settings file is busy or damaged: a busy file stops the save, and
  a damaged one is kept as `config.broken.json`.
- A cut-off upload is refused instead of being queued as a half video.
- Copies of videos that tarjim keeps to work on (uploads and downloads from links, up to 8 GB
  each) are cleared a week after their last use. Results in your downloads folder are not touched.
- Two tool downloads at once no longer leave the engine online for model lookups afterwards.
- Linux: the Claude desktop settings are found in `~/.config`, and starting with the computer
  works when the Python path has spaces.

## 1.0.5 (2026-10-09)

- A video whose title has an apostrophe ("Don't", "I'm") is burned. Before, ffmpeg could not
  open the subtitle file and the job failed.
- A hyphen inside a word stays in dialogue lines ("Est-ce que", "twenty-one"). Before, the first
  hyphen of each speaker's part was removed.
- A translation that comes back empty is a failure, and the next engine is tried. Before, the job
  ended as done with empty subtitles. A single line left empty is listed by the quality check.
- When the chosen engine fails, its own reason is shown (for example "sign in again"), not the
  backup engine's. A reply that is not valid JSON moves on to the next engine.
- A number at the start of speech ("3 things") no longer gets a subtitle at 0:00.
- A missing optional second listener no longer stops a job after listening is done.
- Phone bot: it keeps answering after an unexpected error (a pairing code in non-English letters
  from a stranger used to stop it until the engine restarted), a started job is followed even when
  its first message cannot be shown, and a result that cannot be prepared is reported.

## 1.0.4 (2026-10-09)

- A video sent to the Telegram bot is taken even when Telegram's file server stalls partway: the
  download continues from where it stopped. Before, the bot waited five minutes, started nothing
  and said nothing. The message now shows "Downloading" on the tap, and a download that cannot
  finish is reported with what to do next.

## 1.0.3 (2026-10-08)

- A Grok subscription (SuperGrok, X Premium+) translates through xAI's own program, Grok Build:
  found on the computer, signed in through the browser, with the account's real model list.

## 1.0.2 (2026-10-08)

- A subscription that is installed but signed out can be chosen in the setup plan, and signing in
  happens right there. Before, the choice was greyed out with "sign in first" and nowhere to do it.

## 1.0.1 (2026-10-08)

- Every failure now says where it stopped, what it means and the real reason, in the page, the
  extension and the phone bot, with anything that looks like a key masked. Before, an error tarjim
  did not recognise showed only "Something unexpected went wrong".
- A subscription whose sign-in expired is named as that, with what to do, instead of an unknown
  error.
- The licence names the developer, Indicators (indicators.sa), as the rights holder.

## 1.0.0 (2026-10-08)

The first public release.

### Translate and dub

- Subtitles for any video, from a link or a file, from any language to any language: burned into
  the video or saved as a subtitle file, timed to the speech and aware of who is speaking.
- Dubbing with natural voices (Gemini), studio voices, Fish Audio, or each speaker's own voice on
  your computer (VoxCPM2, chosen in a blind listening test for natural Arabic).
- A glossary for names and terms, and Saudi or standard Arabic style.

### Connect any AI

- A key (Gemini, OpenAI, Anthropic, DeepSeek, OpenRouter, Qwen, Mistral, Groq, xAI, Kimi, GLM,
  MiniMax, OpenCode Zen, or any compatible address), a subscription you already pay for (Claude,
  ChatGPT, GitHub Copilot, Antigravity, OpenCode Go) signed in through the browser, or a model on
  your own computer (Ollama, LM Studio and others, found and started for you).
- Real model names from each provider, with a suggested model for translation.

### Where you use it

- A setup assistant that checks the computer, proposes a plan with a reason for every line and
  downloads only what is needed.
- A browser extension: right-click any video or link. It pairs itself, shows each job's stage and
  keeps your last choice one click away.
- Your phone, iPhone or Android, at home or away, through your own Telegram bot: send a link,
  choose the result, follow every step in one message and get the video back.
- Your AI assistant, through the plugin and MCP tools.
- The interface, the extension and the documentation in 14 languages.

### Stays up to date

- tarjim asks once a day for the latest release number and, when you allow it, updates itself
  while no job is running; the extension reloads itself to match.

### Private by default

- Keys live in the operating system's vault, the engine answers this computer only, the phone bot
  answers one paired account and opens no port, and addresses inside the home network are refused.
