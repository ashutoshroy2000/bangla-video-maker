# Bangla Video Maker

Make vertical (1080×1920) Bangla story videos from stock clips and
narration — **with no AI video generation, so no generation limit and
no per-video cost**.

You write a short story in Bangla, pick a few stock clips, add your
narration audio (or any text-to-speech command), and the tool produces
a finished video with:

- a big Bangla **hook text** overlay for the first 3 seconds
- a **subscribe text** overlay for the last 3 seconds
- each clip centre-cropped to vertical with varied zoom, so no shot
  repeats identically
- an original synthesized music bed, ducked under the voice
- final loudness normalized to −14 LUFS

Bangla text is rendered with PIL + libraqm (correct conjunct/vowel-sign
shaping) — never ffmpeg `drawtext`, which garbles Bangla.

## Requirements

- Python 3.10+
- [ffmpeg](https://ffmpeg.org/) (with `ffprobe`) on your PATH
- Pillow built with libraqm: `pip install Pillow`, plus libraqm on your
  system (e.g. `sudo apt install libraqm-dev` on Debian/Ubuntu)
- A Bengali font, e.g. Noto Sans Bengali
  (`sudo apt install fonts-noto-core`), or point the config at any
  Bengali `.ttf`

Check libraqm is working:

```bash
python3 -c "from PIL import features; print(features.check('raqm'))"  # True
```

## Install

```bash
git clone <this-repo-url>
cd bangla-video-maker
pip install Pillow
```

## Usage

1. Put your stock clips somewhere, e.g. `clips/a.mp4`, `clips/b.mp4`.
2. Record your narration, or prepare a TTS command (see below).
3. Copy `example-config.json` to `config.json` and edit it:

```json
{
  "hook": "ডানা ঝাপটায় সেকেন্ডে ৮০ বার!",
  "lines": [
    "ভাবুন তো, একটা পাখি সেকেন্ডে আশি বার ডানা ঝাপটাতে পারে!",
    "এই ছোট্ট হামিংবার্ড ফুলের সামনে ভেসে থেকে মধু খায়, যেন হেলিকপ্টার।",
    "এমন অবাক পাখির গল্প প্রতিদিন দেখতে সাবস্ক্রাইব করুন!"
  ],
  "clips": ["clips/hummingbird-1.mp4", "clips/hummingbird-2.mp4"],
  "voice_file": "voice.mp3",
  "subscribe_text": "সাবস্ক্রাইব করুন",
  "output": "out.mp4",
  "workdir": "build"
}
```

4. Run it:

```bash
python3 bangla_video_maker.py config.json
```

The narration length drives the whole video: clips are split into
equal slices across it (looped if a clip is shorter than its slice).

### Narration options

Exactly one of these is required:

- `"voice_file": "voice.mp3"` — your own recorded narration audio.
- `"tts_command": "my-tts --lang bn --script {script} --out {voice}"`
  — any text-to-speech CLI. The story lines are written to
  `<workdir>/script.txt` (one line per sentence); `{script}` and
  `{voice}` in the command are replaced with those paths.

### Optional config keys

- `"subscribe_text"` — overlay text for the last 3 seconds
  (default `সাবস্ক্রাইব করুন`).
- `"font"` — path to a Bengali `.ttf` (or set the
  `BANGLA_VIDEO_FONT` environment variable). Otherwise common system
  font paths are tried.
- `"workdir"` — scratch directory for segments/overlays
  (default `build`).

## ⚠️ Stock clip licensing — read this

**You are responsible for the clips you use.** Only use clips you have
verified are free for your use — for example Pexels/Pixabay free-license
clips, or Wikimedia Commons CC0 / CC BY / CC BY-SA / public-domain
clips. Check **each clip's own license page**: some sites that look
"free" also host restricted, personal-use-only clips, which must not
be used in monetized videos. Keep a record of every clip's source and
license, and give credit in your description where the license
requires it (CC BY / CC BY-SA). This tool does not check licenses
for you.

## License

MIT — see [LICENSE](LICENSE). The music bed is synthesized by the
tool itself, so it carries no third-party rights.

---

## বাংলায়

**Bangla Video Maker** দিয়ে স্টক ক্লিপ আর বাংলা ধারাভাষ্য থেকে
উল্লম্ব (1080×1920) বাংলা গল্পের ভিডিও বানানো যায় — **AI ভিডিও
জেনারেশন ছাড়াই, তাই কোনো লিমিট বা প্রতি-ভিডিও খরচ নেই**।

আপনি ছোট্ট একটা বাংলা গল্প লিখবেন, কয়েকটা স্টক ক্লিপ বেছে নেবেন,
নিজের গলায় রেকর্ড করা ধারাভাষ্য (অথবা যেকোনো টেক্সট-টু-স্পিচ
কমান্ড) দেবেন — টুলটি তৈরি ভিডিও বানিয়ে দেবে, যাতে থাকবে:

- প্রথম ৩ সেকেন্ডে বড় বাংলা **হুক লেখা**
- শেষ ৩ সেকেন্ডে **সাবস্ক্রাইব করুন** লেখা
- প্রতিটি ক্লিপ উল্লম্ব আকারে কেটে, জুম বদলে বদলে — একই দৃশ্য
  বারবার নয়
- নিজের তৈরি সিন্থ মিউজিক, গলার নিচে আস্তে করে
- শেষে শব্দের মাত্রা −14 LUFS-এ ঠিক করা

### যা লাগবে

- Python 3.10+
- ffmpeg (সাথে `ffprobe`)
- libraqm-সহ Pillow: `pip install Pillow` এবং সিস্টেমে libraqm
  (Debian/Ubuntu-তে `sudo apt install libraqm-dev`)
- বাংলা ফন্ট, যেমন Noto Sans Bengali
  (`sudo apt install fonts-noto-core`)

### ব্যবহার

1. স্টক ক্লিপ রাখুন, যেমন `clips/a.mp4`, `clips/b.mp4`।
2. নিজের গলায় ধারাভাষ্য রেকর্ড করুন, অথবা TTS কমান্ড ঠিক করুন।
3. `example-config.json` কপি করে `config.json` বানিয়ে নিজের গল্প,
   ক্লিপ আর ভয়েস ফাইলের নাম বসান।
4. চালান:

```bash
python3 bangla_video_maker.py config.json
```

ধারাভাষ্যের দৈর্ঘ্য অনুযায়ী পুরো ভিডিও হবে; ক্লিপগুলো সমান ভাগে
বসবে (ক্লিপ ছোট হলে লুপ হবে)।

ধারাভাষ্যের জন্য দুটির যেকোনো একটি লাগবে:

- `"voice_file": "voice.mp3"` — নিজের রেকর্ড করা অডিও।
- `"tts_command": "..."` — যেকোনো TTS কমান্ড; গল্পের লাইনগুলো
  `<workdir>/script.txt`-এ লেখা হবে, কমান্ডে `{script}` আর
  `{voice}` বসিয়ে দেওয়া হবে।

### ⚠️ স্টক ক্লিপের লাইসেন্স — অবশ্যই পড়ুন

**কোন ক্লিপ ব্যবহার করবেন, তার দায়িত্ব আপনার।** শুধু যাচাই করা
ফ্রি ক্লিপ ব্যবহার করুন — যেমন Pexels/Pixabay-এর ফ্রি লাইসেন্স ক্লিপ,
অথবা Wikimedia Commons-এর CC0 / CC BY / CC BY-SA / পাবলিক ডোমেইন
ক্লিপ। **প্রতিটি ক্লিপের নিজের লাইসেন্স পেজ দেখে যাচাই করুন**:
কিছু "ফ্রি" সাইটে শুধু ব্যক্তিগত ব্যবহারের (restricted) ক্লিপও
থাকে, সেগুলো আয়ের ভিডিওতে ব্যবহার করা যাবে না। প্রতিটি ক্লিপের
উৎস ও লাইসেন্স লিখে রাখুন, আর লাইসেন্সে দরকার হলে (CC BY /
CC BY-SA) ভিডিওর বিবরণে কৃতিত্ব দিন। এই টুল লাইসেন্স যাচাই করে না।

### লাইসেন্স

MIT — [LICENSE](LICENSE) দেখুন। মিউজিক টুলটি নিজেই তৈরি করে, তাই
তাতে অন্য কারো অধিকার নেই।
