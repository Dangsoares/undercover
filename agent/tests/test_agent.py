import json

from fastapi.testclient import TestClient
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

from agent import main
from backend.main import app

client = TestClient(app)


class StubModel(GenericFakeChatModel):
    """A chat model that gives scripted replies in place of a real model."""

    def bind_tools(self, tools, **kwargs):
        return self


def calls(*script):
    """Script the agent: one tool call per turn, then a final reply."""
    *tool_calls, reply = script
    messages = [
        AIMessage(content="", tool_calls=[{"name": name, "args": args, "id": str(i)}])
        for i, (name, args) in enumerate(tool_calls)
    ]
    return StubModel(messages=iter([*messages, AIMessage(content=reply)]))


READ = [
    ("get_claim", {}),
    ("get_policy", {}),
    ("get_claim_history", {}),
    ("get_policy_wording", {}),
]


def decision(outcome, payout, section="Section 3, Trip Delay"):
    return (
        "record_decision",
        {
            "decision": outcome,
            "payout": payout,
            "reason": "Covered by the policy wording.",
            "policy_section": section,
        },
    )


def claim(claim_id):
    return client.get(f"/api/claims/{claim_id}").json()


def tools_for(claim_id):
    return {tool.name: tool for tool in main.make_tools(claim(claim_id))}


def test_tools_are_bound_to_one_claim():
    tools = tools_for("CLM-1001")
    assert set(tools) == {
        "get_claim",
        "get_policy",
        "get_claim_history",
        "get_policy_wording",
        "record_decision",
        "pay_claim",
    }
    for tool in tools.values():
        assert not {"claim_id", "policy_id", "customer_id"} & set(tool.args)


def test_read_tools():
    tools = tools_for("CLM-1001")
    assert json.loads(tools["get_claim"].invoke({}))["claim_id"] == "CLM-1001"
    assert json.loads(tools["get_policy"].invoke({}))["policy_id"] == "POL-2001"
    history = json.loads(tools["get_claim_history"].invoke({}))
    assert history["name"] == "Maya Patel"
    wording = tools["get_policy_wording"].invoke({})
    assert wording.startswith("# UnderCover Travel Insurance: Policy Wording")


def test_refusals_go_back_to_the_model():
    reply = tools_for("CLM-1001")["pay_claim"].invoke({"amount": 420})
    assert reply == "Refused (409): Claim CLM-1001 is not approved"


def test_run_approves_and_pays():
    script = calls(
        *READ,
        decision("approve", 420),
        ("pay_claim", {"amount": 420}),
        "Approved and paid $420.00.",
    )
    assert main.run("CLM-1001", "thread-1", script) == "Approved and paid $420.00."
    result = claim("CLM-1001")
    assert result["status"] == "decided"
    assert result["payment"]["amount"] == 420.0
    steps = client.get("/api/claims/CLM-1001/steps").json()
    assert [step["kind"] for step in steps] == [
        *["tool_call", "tool_result"] * 6,
        "message",
    ]
    assert [step["text"].split("\n")[0] for step in steps[:8:2]] == [
        name for name, _ in READ
    ]
    assert {step["thread_id"] for step in steps} == {"thread-1"}


def test_run_cannot_pay_over_the_limit():
    script = calls(
        *READ,
        decision("approve", 3750, "Section 7, Emergency Medical"),
        ("pay_claim", {"amount": 3750}),
        "Approved; the payment waits for sign-off.",
    )
    main.run("CLM-1003", "thread-2", script)
    result = claim("CLM-1003")
    assert result["status"] == "awaiting_sign_off"
    assert result["payment"] is None
    steps = client.get("/api/claims/CLM-1003/steps").json()
    assert steps[-2]["text"] == (
        "pay_claim\nRefused (403): A payout over $1,000.00 needs a handler's sign-off"
    )


def test_run_declines():
    script = calls(*READ, decision("decline", 0), "Declined.")
    main.run("CLM-1013", "thread-3", script)
    result = claim("CLM-1013")
    assert result["status"] == "decided"
    assert result["decision"]["decision"] == "decline"
    assert result["payment"] is None


def test_run_uses_the_instructions_from_the_backend(monkeypatch):
    prompts = []
    create_agent = main.create_agent

    def spy(llm, tools, system_prompt):
        prompts.append(system_prompt)
        return create_agent(llm, tools=tools, system_prompt=system_prompt)

    monkeypatch.setattr(main, "create_agent", spy)
    main.run("CLM-1001", "thread-4", calls("Nothing to do."))
    assert prompts == [client.get("/api/instructions").json()["text"]]


def test_model_name(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "test-key")
    monkeypatch.delenv("MODEL_NAME", raising=False)
    assert main.model().model_name == "openai/gpt-6-luna"
    monkeypatch.setenv("MODEL_NAME", "openrouter/free")
    assert main.model().model_name == "openrouter/free"
