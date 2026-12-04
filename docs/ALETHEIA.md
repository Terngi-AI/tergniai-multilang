# Aletheia: 51 experimental languages

Terngi AI translates into 51 more local languages when you run
[Aletheia AI's `gemma-3-270m-translate-best`](https://huggingface.co/Aletheia-ng/gemma-3-270m-translate-best)
and point `ALETHEIA_URL` at it. With them, the API covers **160 languages**: the 109 the
other providers handle, plus these 51, among them Tiv, Efik, Edo, Urhobo, Ibibio, Esan, Isoko
and Okpe in Nigeria, and Krio, Kikuyu, Fon, Bemba and Lozi elsewhere in Africa.

The model has 270M parameters and needs well under 1 GB of RAM, so it runs on a CPU next to
the API. Without `ALETHEIA_URL`, nothing changes: `GET /v1/languages` lists 109.

## What to expect

- **Translation targets only.** `/v1/translate` and `/v1/translate/batch` translate *into*
  these languages. Nothing translates *from* them, detects them, or answers in them in chat,
  the agent or WhatsApp (a 400 says so).
- **From English, or through English.** The model translates English into each language.
  Text in another language is first translated into English by your other providers, so the
  meaning can shift twice.
- **Modest accuracy.** The model card reports chrF++ of about 20–35 for most of these languages
  (Tiv 22.4, Efik 23.4, Ibibio 20.4) and nothing for Edo, Urhobo, Esan, Isoko and Okpe, which
  have no public test set. For comparison, Hausa from a large provider gets about 45. Many
  sentences will be wrong, and some will read fluently while saying something else. Have a
  native speaker check anything you publish, and don't use it unreviewed for health, legal or
  safety information.
- **Every result is flagged.** Responses carry `"experimental": true` and
  `"attribution": "Translation models by Aletheia AI"`. The output checks still run: a
  translation whose numbers or links don't match the English comes back with
  `"verified": false` and isn't cached.
- **One fixed prompt.** The model takes no glossary, formality or notes; they're ignored.
- **Sentence by sentence.** Text is sent line by line, and lines over 400 characters sentence
  by sentence (at most 60 pieces per request), since the model is trained on single sentences
  and short paragraphs.
- **Your own server.** Text goes only to the server at `ALETHEIA_URL`, so `PII_MASKING` doesn't
  apply to this step (placeholders would confuse a model this small).

## Licence and attribution

Free for commercial use with attribution. Wherever you use the model or show text it
generated, credit **"Translation models by Aletheia AI"** (the API returns it as
`attribution` with every experimental translation) and cite:

```
@misc{Gemma_mt_2026,
  title  = {English-to-African-language translation with small Gemma-3 models: supervised fine-tuning and reinforcement learning},
  author = {{AletheiaAI}},
  year   = {2026},
}
```

The weights are a derivative of Google Gemma 3, so the
[Gemma Terms of Use](https://ai.google.dev/gemma/terms) and its Prohibited Use Policy apply too.

## Running it

Terngi AI calls the model through any OpenAI-compatible server. It sends the model's training
prompt exactly (`Translate the text to Tiv:  <text>`, two spaces after the colon, no system
message), decodes greedily, and strips the language tag the model writes before each
translation.

### On a CPU, with llama.cpp (recommended)

[llama.cpp](https://github.com/ggml-org/llama.cpp) needs the model in GGUF format. Convert it
once (about 285 MB):

**1. Download the model:**

```bash
mkdir -p ~/aletheia/hf && cd ~/aletheia/hf
for f in config.json generation_config.json model.safetensors tokenizer.json tokenizer_config.json chat_template.jinja; do
  curl -fsSLO "https://huggingface.co/Aletheia-ng/gemma-3-270m-translate-best/resolve/main/$f"
done
```

**2. Remove the stray image token.** The tokenizer includes `<image_soft_token>` (ID 262144),
left over from Gemma 3's image models. It sits beyond the model's 262,144-token vocabulary, so
the converter stops with `AssertionError` in `get_vocab_base`. This text-only model never uses
it, so removing it changes no translation:

```bash
cd ~/aletheia/hf
python3 - <<'EOF'
import json, pathlib
d = pathlib.Path(".")
vocab_size = json.loads((d / "config.json").read_text())["vocab_size"]

tok = json.loads((d / "tokenizer.json").read_text())
before = len(tok["added_tokens"])
tok["added_tokens"] = [t for t in tok["added_tokens"] if t["id"] < vocab_size]
(d / "tokenizer.json").write_text(json.dumps(tok, ensure_ascii=False))

cfg = json.loads((d / "tokenizer_config.json").read_text())
dec = cfg.get("added_tokens_decoder", {})
for k in [k for k in dec if int(k) >= vocab_size]:
    del dec[k]
# Named here too; left in, loading the tokenizer would add it back
if cfg.get("image_token") == "<image_soft_token>":
    del cfg["image_token"]
cfg.get("model_specific_special_tokens", {}).pop("image_token", None)
(d / "tokenizer_config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2))
print(f"removed {before - len(tok['added_tokens'])} token(s) with id >= {vocab_size}")
EOF
```

It prints `removed 1 token(s) with id >= 262144`.

**3. Convert to GGUF.** 8-bit (`q8_0`) keeps nearly all the quality:

```bash
docker run --rm -v "$HOME/aletheia:/models" ghcr.io/ggml-org/llama.cpp:full \
  --convert --outtype q8_0 --outfile /models/aletheia-q8_0.gguf /models/hf
```

It ends with `Model successfully exported to /models/aletheia-q8_0.gguf`.

**4. Run the server.** Keep it off the internet: here it listens only on the Docker bridge,
where containers on the same machine can reach it:

```bash
docker run -d --name aletheia --restart always \
  -p 172.17.0.1:8300:8080 -v "$HOME/aletheia:/models:ro" \
  ghcr.io/ggml-org/llama.cpp:server \
  -m /models/aletheia-q8_0.gguf --host 0.0.0.0 --port 8080 -c 4096 --jinja
```

Pin the image by digest in production.

**5. Check that it translates:**

```bash
curl -s http://172.17.0.1:8300/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"Translate the text to Tiv:  Good morning, how are you?"}],"temperature":0}' \
  | python3 -c "import json,sys; print(json.load(sys.stdin)['choices'][0]['message']['content'])"
```

The reply is one line that starts with `tiv` (Terngi AI removes that tag).

**6. Point Terngi AI at it** and restart the API:

```bash
ALETHEIA_URL=http://172.17.0.1:8300/v1
```

`GET /v1/languages` then lists 160 languages, with the 51 experimental codes under
`experimental`. To offer only some, set `ALETHEIA_LANGUAGES=tiv,efi` (empty means all 51).

### With a GPU

vLLM can serve the model directly, with no conversion:

```bash
vllm serve Aletheia-ng/gemma-3-270m-translate-best --dtype bfloat16 --max-model-len 4096 --port 8300
```

Then set `ALETHEIA_URL=http://<host>:8300/v1`.

## The languages

Quality is the model card's reported chrF++ and test set, where there is one.

| Language | Code | Reported quality |
|---|---|---|
| Acholi | `ach` | chrF++ 22.9 (SmolSent, 76) |
| Bambara | `bm` | chrF++ 23.3 (FLORES+, 48) |
| Basaa | `bas` | not measured |
| Bemba | `bem` | chrF++ 32.3 (FLORES+, 48) |
| Cameroon Pidgin | `wes` | not measured |
| Congo Swahili | `swc` | not measured |
| Dagbani | `dag` | chrF++ 28.5 (GlotStoryBook, 106) |
| Dholuo (Luo) | `luo` | chrF++ 30.0 (FLORES+, 48) |
| Duala | `dua` | not measured |
| Dyula | `dyu` | chrF++ 16.9 (FLORES+, 48) |
| Edo (Bini) | `bin` | not measured |
| Efik | `efi` | chrF++ 23.4 (SmolSent, 76) |
| Esan | `ish` | not measured |
| Fon | `fon` | chrF++ 19.7 (FLORES+, 48) |
| Ghomala | `bbj` | not measured |
| Herero | `hz` | chrF++ 25.0 (GlotStoryBook, 510) |
| Ibibio | `ibb` | chrF++ 20.4 (IbomMT, 48) |
| Isoko | `iso` | not measured |
| Kabiye | `kbp` | chrF++ 19.9 (FLORES+, 48) |
| Kabuverdianu | `kea` | chrF++ 25.4 (FLORES+, 48) |
| Kabyle | `kab` | chrF++ 26.1 (FLORES+, 48) |
| Kamba | `kam` | chrF++ 22.7 (FLORES+, 48) |
| Kaonde | `kqn` | chrF++ 34.0 (GlotStoryBook, 387) |
| Kikongo | `kg` | chrF++ 15.3 (SmolSent, 76) |
| Kikuyu | `ki` | chrF++ 28.7 (FLORES+, 48) |
| Kimbundu | `kmb` | chrF++ 24.1 (FLORES+, 48) |
| Krio | `kri` | chrF++ 21.1 (SmolSent, 76) |
| Kuanyama | `kj` | chrF++ 31.6 (GlotStoryBook, 487) |
| Lozi | `loz` | chrF++ 35.5 (GlotStoryBook, 897) |
| Luba-Kasai | `lua` | chrF++ 31.2 (FLORES+, 48) |
| Lunda | `lun` | chrF++ 29.1 (GlotStoryBook, 387) |
| Makhuwa | `vmw` | chrF++ 26.2 (FLORES+, 48) |
| Mooré (Mossi) | `mos` | chrF++ 22.1 (FLORES+, 48) |
| Ndau | `ndc` | chrF++ 19.6 (SmolSent, 76) |
| Nuer | `nus` | chrF++ 21.6 (FLORES+, 48) |
| Nyankore | `nyn` | chrF++ 21.4 (SmolSent, 76) |
| Okpe | `oke` | not measured |
| Sango | `sg` | chrF++ 32.9 (FLORES+, 48) |
| Sena | `seh` | chrF++ 28.1 (FLORES-MOZ, 48) |
| Sidama | `sid` | not measured |
| Swati | `ss` | chrF++ 33.9 (FLORES+, 48) |
| Tachelhit | `shi` | not measured (benchmark in another script) |
| Tiv | `tiv` | chrF++ 22.4 (SmolSent, 76) |
| Tsonga | `ts` | chrF++ 41.3 (FLORES+, 48) |
| Tswa | `tsc` | chrF++ 17.9 (GlotStoryBook, 100) |
| Tumbuka | `tum` | chrF++ 30.8 (FLORES+, 48) |
| Umbundu | `umb` | chrF++ 24.7 (FLORES+, 48) |
| Urhobo | `urh` | not measured |
| Venda | `ve` | chrF++ 38.7 (NTREX, 1201) |
| Wolaytta | `wal` | not measured |
| Yao | `yao` | not measured |

The model card lists eight more languages as "zero-shot (unsupported)": Kanuri, Fante, Ga,
Luyia, Mende, North Ndebele, Tamazight and Fula. They aren't enabled. Languages the other
providers already translate (Yoruba, Hausa, Igbo, Swahili and the rest of the 109) never use
Aletheia.
