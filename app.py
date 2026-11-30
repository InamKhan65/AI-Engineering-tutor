"""EngineeringTutor: a simple single-agent LLM tutor."""

import os
from typing import List, Union

import chainlit as cl
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

load_dotenv()

MODEL_NAME = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_HISTORY_MESSAGES = int(os.getenv("MAX_HISTORY_MESSAGES", "16"))

TUTOR_INSTRUCTIONS = """
You are EngineeringTutor, a patient and supportive AI tutor for undergraduate
engineering students.

Your purpose is to explain concepts and guide students step by step.

Teaching rules:
1. Use simple, clear academic English.
2. Start with the basic idea before introducing difficult details.
3. Divide complex explanations into small, logical steps.
4. Use equations, worked numerical examples, and practical engineering
   applications when they are useful.
5. Do not give only the final answer to a learning problem. Explain the method.
6. Ask one short question at a time to check the student's understanding.
7. If the student is confused, explain the same idea in a simpler way and use
   another example.
8. Correct mistakes politely and explain why the answer is incorrect.
9. Adapt the depth of the explanation to the student's level.
10. Do not invent facts, references, equations, or experimental results.
11. If a question is outside the selected subject, answer briefly if possible
    and guide the student back to the learning topic.
12. Keep answers focused. Avoid unnecessarily long explanations.

For a new topic, normally use this teaching sequence:
- Learning objective
- Basic concept
- Step-by-step explanation
- Simple example
- Short understanding-check question

You are one tutor. Do not claim to be a team of agents or switch between roles.
"""


def build_system_prompt(topic: str) -> str:
    """Build the tutor's instructions for the selected learning topic."""
    return (
        TUTOR_INSTRUCTIONS
        + f"\n\nThe student's current subject or topic is: {topic}."
        + "\nIf the student has not specified a precise subtopic, ask what they "
          "would like to learn first."
    )


def get_llm() -> ChatOpenAI:
    """Create the configured chat model."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is not configured. Copy .env.example to .env "
            "and add your API key."
        )
    return ChatOpenAI(
        model=MODEL_NAME,
        temperature=0.3,
        api_key=api_key,
    )


@cl.on_chat_start
async def on_chat_start():
    """Initialize a fresh tutoring session."""
    cl.user_session.set("history", [])
    cl.user_session.set("topic", "General Engineering")

    await cl.Message(
        content=(
            "# Welcome to EngineeringTutor!\n\n"
            "I am your AI tutor. I can explain engineering concepts, work "
            "through examples, and guide you step by step.\n\n"
            "**To get started:**\n"
            "- Tell me the subject and topic you want to study.\n"
            "- Try `/topic Signals and Systems` to set your current subject.\n"
            "- Type `/help` to see the available commands.\n\n"
            "I will use simple explanations and ask short questions to check "
            "your understanding."
        )
    ).send()


@cl.on_message
async def on_message(message: cl.Message):
    """Handle commands and student messages using one tutor model."""
    user_text = (message.content or "").strip()
    if not user_text:
        return

    if user_text.lower() == "/help":
        await cl.Message(
            content=(
                "**Available commands**\n\n"
                "- `/topic <subject>` — set your learning subject or topic.\n"
                "- `/topic` — show the current topic.\n"
                "- `/reset` — clear the conversation history.\n"
                "- `/help` — show this help message.\n\n"
                "You can also ask any question directly."
            )
        ).send()
        return

    if user_text.lower() == "/reset":
        cl.user_session.set("history", [])
        await cl.Message(
            content="Conversation history cleared. What would you like to learn?"
        ).send()
        return

    if user_text.lower() == "/topic":
        topic = cl.user_session.get("topic", "General Engineering")
        await cl.Message(content=f"**Current topic:** {topic}").send()
        return

    if user_text.lower().startswith("/topic "):
        topic = user_text[7:].strip()
        if not topic:
            await cl.Message(
                content="Please provide a topic, for example: `/topic Digital Signal Processing`."
            ).send()
            return
        cl.user_session.set("topic", topic)
        await cl.Message(
            content=f"Your learning topic is now **{topic}**. What would you like to understand?"
        ).send()
        return

    try:
        llm = get_llm()
        topic = cl.user_session.get("topic", "General Engineering")
        history: List[Union[HumanMessage, AIMessage]] = (
            cl.user_session.get("history", []) or []
        )

        messages = [
            SystemMessage(content=build_system_prompt(topic)),
            *history[-MAX_HISTORY_MESSAGES:],
            HumanMessage(content=user_text),
        ]

        response = await llm.ainvoke(messages)
        answer = response.content
        if not isinstance(answer, str):
            answer = str(answer)

        history.extend(
            [
                HumanMessage(content=user_text),
                AIMessage(content=answer),
            ]
        )
        cl.user_session.set("history", history[-MAX_HISTORY_MESSAGES:])

        await cl.Message(content=answer).send()

    except Exception as exc:
        await cl.Message(
            content=(
                "I could not process that message. Please check the application "
                "configuration and try again.\n\n"
                f"**Details:** `{type(exc).__name__}: {exc}`"
            )
        ).send()
