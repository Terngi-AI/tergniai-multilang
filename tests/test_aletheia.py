"""
Tests for the experimental languages translated by Aletheia AI's model (docs/ALETHEIA.md)
"""

import json

import httpx
import pytest
import respx

import config
from services import aletheia

ALETHEIA = "http://aletheia.test/v1"
ALETHEIA_URL = ALETHEIA + "/chat/completions"
TRANSLATE_URL = config.AZURE_TRANSLATOR_ENDPOINT + "/translate"


@pytest.fixture
def enabled(monkeypatch):
    monkeypatch.setattr(config, "ALETHEIA_URL", ALETHEIA)
    monkeypatch.setattr(config, "ALETHEIA_LANGUAGES", [])


def says(*texts: str):
    return [httpx.Response(200, json={"choices": [{"message": {"content": t}}]}) for t in texts]


def sent_prompts(route):
    return [json.loads(c.request.content)["messages"] for c in route.calls]


def translate(client, content, to="tiv", source="en"):
    return client.post(
        "/v1/translate", json={"content": content, "from_language": source, "to_language": to}
    )


# --- which languages are offered ------------------------------------------------------


def test_there_are_51_and_none_clash_with_the_supported_ones():
    assert len(config.EXPERIMENTAL_LANGUAGES) == 51
    assert not set(config.EXPERIMENTAL_LANGUAGES) & set(config.SUPPORTED_LANGUAGES)
    assert len({**config.SUPPORTED_LANGUAGES, **config.EXPERIMENTAL_LANGUAGES}) == 160


def test_not_offered_without_aletheia(client):
    body = client.get("/v1/languages").json()
    assert len(body["languages"]) == 109
    assert body["experimental"] == []
    assert translate(client, "Hello").status_code == 400


def test_offered_with_aletheia(client, enabled):
    body = client.get("/v1/languages").json()
    assert len(body["languages"]) == 160
    assert len(body["experimental"]) == 51
    assert body["languages"]["tiv"] == "Tiv" and body["languages"]["urh"] == "Urhobo"


def test_aletheia_languages_limits_them(client, enabled, monkeypatch):
    monkeypatch.setattr(config, "ALETHEIA_LANGUAGES", ["tiv", "efi"])
    assert client.get("/v1/languages").json()["experimental"] == ["efi", "tiv"]
    assert translate(client, "Hello", to="bin").status_code == 400


# --- translating ------------------------------------------------------------------------


@respx.mock
def test_english_to_tiv_uses_the_training_prompt(client, enabled):
    route = respx.post(ALETHEIA_URL).mock(side_effect=says("tiv Mhen u ken"))

    response = translate(client, "Good morning")

    assert response.status_code == 200
    body = response.json()
    assert body["translated_text"] == "Mhen u ken"  # the language tag is stripped
    assert body["experimental"] is True
    assert body["attribution"] == "Translation models by Aletheia AI"
    assert body["verified"] is True
    assert sent_prompts(route) == [
        [{"role": "user", "content": "Translate the text to Tiv:  Good morning"}]
    ]
    assert json.loads(route.calls[0].request.content)["temperature"] == 0


@respx.mock
def test_other_languages_go_through_english(client, enabled):
    azure = respx.post(TRANSLATE_URL).mock(
        return_value=httpx.Response(200, json=[{"translations": [{"text": "Good morning"}]}])
    )
    route = respx.post(ALETHEIA_URL).mock(side_effect=says("Mhen u ken"))

    response = translate(client, "Ẹ káàárọ̀", source="yo")

    assert response.json()["translated_text"] == "Mhen u ken"
    assert "to=en" in str(azure.calls[0].request.url)
    assert sent_prompts(route)[0][0]["content"].endswith(":  Good morning")


def test_nothing_translates_from_an_experimental_language(client, enabled):
    response = translate(client, "Mhen u ken", to="en", source="tiv")
    assert response.status_code == 400
    assert "experimental" in response.text


def test_chat_cant_reply_in_an_experimental_language(client, enabled):
    response = client.post(
        "/v1/chat", json={"message": "Hello", "language": "en", "reply_language": "tiv"}
    )
    assert response.status_code == 400


@respx.mock
def test_lines_and_long_paragraphs_are_sent_piece_by_piece(client, enabled):
    long_line = "First sentence here. " * 25  # over 400 characters
    route = respx.post(ALETHEIA_URL).mock(side_effect=says(*["Ka"] * 30))

    response = translate(client, f"Hello\n\n{long_line.strip()}")

    lines = response.json()["translated_text"].split("\n")
    assert lines[0] == "Ka" and lines[1] == ""
    assert lines[2] == " ".join(["Ka"] * 25)
    assert route.call_count == 26


@respx.mock
def test_byte_tokens_and_odd_spaces_are_cleaned(client, enabled):
    route = respx.post(ALETHEIA_URL).mock(side_effect=says("Caf<0xC3><0xA9>  u"))

    response = translate(client, "Café open")

    assert response.json()["translated_text"] == "Café u"
    assert sent_prompts(route)[0][0]["content"].endswith(":  Café open")


@respx.mock
def test_a_changed_number_is_unverified_and_not_cached(client, enabled):
    route = respx.post(ALETHEIA_URL).mock(side_effect=says("Ka 3 ngu", "Ka 3 ngu"))

    first = translate(client, "Take 2 tablets")
    second = translate(client, "Take 2 tablets")

    assert first.json()["verified"] is False
    assert second.json()["verified"] is False
    assert route.call_count == 2


@respx.mock
def test_good_results_are_cached(client, enabled):
    route = respx.post(ALETHEIA_URL).mock(side_effect=says("Mhen u ken"))

    translate(client, "Good morning")
    again = translate(client, "Good morning")

    assert again.json()["translated_text"] == "Mhen u ken"
    assert route.call_count == 1


@respx.mock
def test_a_text_with_an_email_address_is_not_cached(client, enabled):
    # Aletheia can't be sent masked text, so personal data stays out of the cache (#204)
    route = respx.post(ALETHEIA_URL).mock(
        side_effect=says("Ngohol ada@example.com", "Ngohol ada@example.com")
    )

    translate(client, "Write to ada@example.com")
    again = translate(client, "Write to ada@example.com")

    assert again.json()["translated_text"] == "Ngohol ada@example.com"
    assert route.call_count == 2


@respx.mock
def test_aletheia_down_is_a_502(client, enabled):
    respx.post(ALETHEIA_URL).mock(side_effect=httpx.ConnectError("down"))
    response = translate(client, "Good morning")
    assert response.status_code == 502
    assert "down" not in response.text


def test_too_many_sentences_are_refused(client, enabled):
    response = translate(client, "\n".join(["Hi."] * 61))
    assert response.status_code == 502


@respx.mock
def test_batch_into_an_experimental_language(client, enabled):
    respx.post(ALETHEIA_URL).mock(side_effect=says("A", "B"))

    response = client.post(
        "/v1/translate/batch",
        json={"texts": ["one", "two"], "from_language": "en", "to_language": "efi"},
    )

    body = response.json()
    assert body["translations"] == ["A", "B"]
    assert body["experimental"] is True and body["attribution"]


def test_unit_helpers():
    assert aletheia.prompt("Hi", "bin") == "Translate the text to Edo:  Hi"
    assert aletheia.pieces("a\n\nb") == [["a"], [], ["b"]]
    assert aletheia.decode_byte_tokens("<0xE2><0x80><0xAF>x") == " x"
