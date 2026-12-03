"""
Tests for summarising the messages a long conversation drops (#147)
"""

import json

import httpx
import pytest
import respx

import config
from services import conversations, summary
from tests.conftest import GROQ_URL

CHAT_URL = GROQ_URL + "/chat/completions"


def answer(text: str) -> httpx.Response:
    return httpx.Response(
        200, json={"choices": [{"message": {"role": "assistant", "content": text}}]}
    )


def is_summary_call(request) -> bool:
    return json.loads(request.content)["messages"][0]["content"].startswith("You keep the memory")


def transcript(request):
    return json.loads(json.loads(request.content)["messages"][1]["content"])


@pytest.fixture
def summaries_on(monkeypatch):
    monkeypatch.setattr(config, "CONVERSATION_SUMMARY", True)
    monkeypatch.setattr(config, "CONVERSATION_MAX_CHARS", 12)
    monkeypatch.setattr(config, "CONVERSATION_SUMMARY_MAX_CHARS", 60)
    conversations.clear()


async def chat_turns(conversation_id, *texts):
    for text in texts:
        await conversations.append(
            conversation_id,
            "owner",
            {"role": "user", "content": text},
            {"role": "assistant", "content": "ok"},
        )


@respx.mock
async def test_dropped_messages_are_summarised_within_budget(summaries_on):
    route = respx.post(CHAT_URL).mock(
        return_value=answer("The user is Ada, a nurse in Jos, asking about vaccines. " * 5)
    )
    conversation_id = await conversations.create("owner")

    await chat_turns(conversation_id, "I'm Ada", "two", "three")

    messages, text = await conversations.get_with_summary(conversation_id, "owner")
    assert [m["content"] for m in messages] == ["two", "ok", "three", "ok"]
    assert text.startswith("The user is Ada")
    assert len(text) <= 60
    assert [m["content"] for m in transcript(route.calls.last.request)["messages"]] == [
        "I'm Ada",
        "ok",
    ]


@respx.mock
async def test_the_summary_is_updated_incrementally(summaries_on):
    route = respx.post(CHAT_URL).mock(side_effect=[answer("First summary."), answer("Second.")])
    conversation_id = await conversations.create("owner")

    await chat_turns(conversation_id, "I'm Ada", "two", "three", "four")

    assert route.call_count == 2
    second = transcript(route.calls[1].request)
    assert second["previous_summary"] == "First summary."
    # "four" doesn't fit next to "three" in 12 characters, so both earlier turns go
    assert [m["content"] for m in second["messages"]] == ["two", "ok", "three", "ok"]
    assert (await conversations.get_with_summary(conversation_id, "owner"))[1] == "Second."


@respx.mock
async def test_a_failed_summary_call_does_not_break_the_chat(summaries_on):
    respx.post(CHAT_URL).mock(return_value=httpx.Response(500))
    conversation_id = await conversations.create("owner")

    await chat_turns(conversation_id, "I'm Ada", "two", "three")  # must not raise

    messages, text = await conversations.get_with_summary(conversation_id, "owner")
    assert [m["content"] for m in messages] == ["two", "ok", "three", "ok"]
    assert text is None


@respx.mock
async def test_off_by_default(monkeypatch):
    monkeypatch.setattr(config, "CONVERSATION_MAX_CHARS", 12)
    conversations.clear()
    route = respx.post(CHAT_URL)
    conversation_id = await conversations.create("owner")

    await chat_turns(conversation_id, "I'm Ada", "two", "three")

    assert not route.called
    assert (await conversations.get_with_summary(conversation_id, "owner"))[1] is None


@respx.mock
async def test_nothing_dropped_means_no_summary_call(summaries_on, monkeypatch):
    monkeypatch.setattr(config, "CONVERSATION_MAX_CHARS", 20000)
    route = respx.post(CHAT_URL)
    conversation_id = await conversations.create("owner")

    await chat_turns(conversation_id, "one", "two")

    assert not route.called


@respx.mock
async def test_the_summary_belongs_to_the_owner(summaries_on):
    respx.post(CHAT_URL).mock(return_value=answer("The user is Ada."))
    conversation_id = await conversations.create("owner")
    await chat_turns(conversation_id, "I'm Ada", "two", "three")

    assert await conversations.get_with_summary(conversation_id, "someone else") is None


def test_clip_cuts_at_a_word():
    assert summary._clip("one two three four", 10) == "one two…"
    assert summary._clip("  short\n text ", 50) == "short text"


@respx.mock
def test_chat_sends_the_summary_and_export_labels_it(client, monkeypatch):
    monkeypatch.setattr(config, "CONVERSATION_SUMMARY", True)
    monkeypatch.setattr(config, "CONVERSATION_MAX_CHARS", 40)
    agent_prompts = []

    def respond(request):
        if is_summary_call(request):
            return answer("The user's name is Ada.")
        agent_prompts.append(json.loads(request.content)["messages"][0]["content"])
        return answer("Noted.")

    respx.post(CHAT_URL).mock(side_effect=respond)

    body = {"message": "Hi, my name is Ada and I live in Jos", "language": "en"}
    conversation_id = client.post("/v1/chat", json=body).json()["conversation_id"]
    for text in ["Second message here", "Third message here", "What is my name?"]:
        client.post(
            "/v1/chat",
            json={"message": text, "language": "en", "conversation_id": conversation_id},
        )

    assert "Earlier in this conversation" in agent_prompts[-1]
    assert "The user's name is Ada." in agent_prompts[-1]
    assert "Earlier in this conversation" not in agent_prompts[0]

    export = client.get(f"/v1/chat/{conversation_id}/export").json()
    assert export["summary"] == "The user's name is Ada."
    assert all("Ada" not in m["content"] for m in export["messages"])
    history = client.get(f"/v1/chat/{conversation_id}").json()
    assert all(m["role"] in ("user", "assistant") for m in history["messages"])
