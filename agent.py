from typing import List, Dict, Optional
from openai import OpenAI
from prompts import SYSTEM_PROMPT
from tools import score_answer, decide_next_step
import json


class InterviewAgent:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.messages: List[Dict[str, str]] = [
            {"role": "system", "content": SYSTEM_PROMPT}
        ]
        self.finished = False

    def step(self, user_answer: Optional[str] = None) -> str:
        if user_answer:
            self.messages.append({"role": "user", "content": user_answer})

        tools_spec = [
            {
                "type": "function",
                "function": {
                    "name": "score_answer",
                    "description": "Score a candidate's free-text answer on knowledge, depth, and communication (1-5).",
                    "parameters": {
                        "type": "object",
                        "properties": {"answer": {"type": "string"}},
                        "required": ["answer"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "decide_next_step",
                    "description": "Decide the next interview action based on scores.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "scores": {
                                "type": "object",
                                "additionalProperties": {"type": "integer"},
                            }
                        },
                        "required": ["scores"],
                    },
                },
            },
        ]

        response = self.client.chat.completions.create(
            model="gpt-4.1",
            messages=self.messages,
            temperature=0.2,
            tools=tools_spec,
            tool_choice="auto",
        )
        msg = response.choices[0].message

        if getattr(msg, "tool_calls", None):
            self.messages.append({
                "role": "assistant",
                "content": msg.content,
                "tool_calls": [
                    {
                        "id": c.id,
                        "type": "function",
                        "function": {
                            "name": c.function.name,
                            "arguments": c.function.arguments,
                        },
                    }
                    for c in msg.tool_calls
                ],
            })

            for call in msg.tool_calls:
                fn_name = call.function.name
                args = json.loads(call.function.arguments or "{}")

                if fn_name == "score_answer":
                    result = score_answer(args.get("answer", ""))
                elif fn_name == "decide_next_step":
                    result = decide_next_step(args.get("scores", {}))
                else:
                    result = {"error": f"Unknown tool {fn_name}"}

                self.messages.append({
                    "role": "tool",
                    "tool_call_id": call.id,
                    "name": fn_name,
                    "content": json.dumps(result),
                })

            response = self.client.chat.completions.create(
                model="gpt-4.1",
                messages=self.messages,
                temperature=0.2,
            )
            msg = response.choices[0].message

        assistant_msg = msg.content or ""
        self.messages.append({"role": "assistant", "content": assistant_msg})
        return assistant_msg