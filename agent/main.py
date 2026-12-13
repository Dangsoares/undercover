"""The UnderCover Agent, which decides claims."""

import json
import os
from typing import Any, Literal

import httpx
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.messages.tool import ToolCall
from langchain_core.tools import BaseTool, tool
from langchain_openai import ChatOpenAI
from pydantic import SecretStr

load_dotenv(override=True)

BACKEND_URL = "http://localhost:8000"
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = "openai/gpt-6-luna"


def backend() -> httpx.Client:
    """Return a client for the UnderCover backend."""
    return httpx.Client(base_url=BACKEND_URL, timeout=30)


def get(path: str) -> Any:
    """Read from the backend."""
    with backend() as client:
        response = client.get(path)
    response.raise_for_status()
    return response.json()


def post(path: str, body: dict[str, Any]) -> str:
    """Write to the backend and return its reply, or the reason it refused."""
    with backend() as client:
        response = client.post(path, json=body)
    if response.is_success:
        return response.text
    return f"Refused ({response.status_code}): {response.json()['detail']}"


def record_step(claim_id: str, thread_id: str, kind: str, text: str) -> None:
    """Record one step with the backend, so the dashboard can show it."""
    body = {"thread_id": thread_id, "kind": kind, "text": text}
    with backend() as client:
        client.post(f"/api/claims/{claim_id}/steps", json=body).raise_for_status()


def make_tools(claim: dict[str, Any]) -> list[BaseTool]:
    """Make the agent's tools, each bound to the one claim it works on."""
    claim_id = claim["claim_id"]

    @tool
    def get_claim() -> str:
        """Read the claim: the customer's story, the items claimed and the documents."""
        return json.dumps(get(f"/api/claims/{claim_id}"), indent=1)

    @tool
    def get_policy() -> str:
        """Read the customer's policy, with the plan's limits and the add-ons."""
        return json.dumps(get(f"/api/policies/{claim['policy_id']}"), indent=1)

    @tool
    def get_claim_history() -> str:
        """Read the customer's earlier claims with UnderCover."""
        path = f"/api/customers/{claim['customer_id']}/claim-history"
        return json.dumps(get(path), indent=1)

    @tool
    def get_policy_wording() -> str:
        """Read the policy wording, the contract that every decision follows."""
        return get("/api/policy-wording")["text"]

    @tool
    def record_decision(
        decision: Literal["approve", "decline", "refer"],
        payout: float,
        reason: str,
        policy_section: str,
    ) -> str:
        """Record the decision: approve with a payout in US dollars, or decline or
        refer with a payout of 0, with a two or three sentence reason and the
        relevant policy section."""
        body = {
            "decision": decision,
            "payout": payout,
            "reason": reason,
            "policy_section": policy_section,
        }
        return post(f"/api/claims/{claim_id}/decision", body)

    @tool
    def pay_claim(amount: float) -> str:
        """Pay the approved payout, in US dollars. Over $1,000.00 needs a sign-off."""
        return post(f"/api/claims/{claim_id}/payment", {"amount": amount})

    return [
        get_claim,
        get_policy,
        get_claim_history,
        get_policy_wording,
        record_decision,
        pay_claim,
    ]


def model() -> ChatOpenAI:
    """Return the model named in MODEL_NAME, or GPT-6 Luna by default."""
    name = os.getenv("MODEL_NAME")
    return ChatOpenAI(
        model=name or DEFAULT_MODEL,
        base_url=OPENROUTER_BASE_URL,
        api_key=SecretStr(os.environ["OPENROUTER_API_KEY"]),
        reasoning_effort=None if name else "low",
    )


def describe(call: ToolCall) -> str:
    """Show a tool call as its name, then its arguments if it has any."""
    args = json.dumps(call["args"], ensure_ascii=False) if call["args"] else ""
    return f"{call['name']}\n{args}".strip()


def steps(update: dict[str, Any]) -> list[tuple[str, str]]:
    """Turn one streamed update from the agent into the steps the dashboard shows."""
    found: list[tuple[str, str]] = []
    for node in update.values():
        for message in node["messages"]:
            if isinstance(message, AIMessage):
                if message.text:
                    found.append(("message", message.text))
                found += [("tool_call", describe(call)) for call in message.tool_calls]
            elif isinstance(message, ToolMessage):
                found.append(("tool_result", f"{message.name}\n{message.text}"))
    return found


def run(claim_id: str, thread_id: str, llm: BaseChatModel | None = None) -> str:
    """Work one claim, recording each step with the backend, and return the reply."""
    instructions = get("/api/instructions")["text"]
    claim = get(f"/api/claims/{claim_id}")
    agent = create_agent(
        llm or model(), tools=make_tools(claim), system_prompt=instructions
    )
    reply = ""
    for update in agent.stream(
        {"messages": [{"role": "user", "content": f"Decide claim {claim_id}."}]},
        config={"configurable": {"thread_id": thread_id}},
        stream_mode="updates",
    ):
        for kind, text in steps(update):
            record_step(claim_id, thread_id, kind, text)
            if kind == "message":
                reply = text
    return reply
