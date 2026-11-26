import subprocess
import time
from decimal import Decimal, InvalidOperation
import operator
import re

import pyautogui
from Quartz import CGEventCreateKeyboardEvent, CGEventPost, kCGHIDEventTap
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_ollama import ChatOllama


def enter_calculation(expression: str) -> None:

    subprocess.run(["open", "-a", "Calculator"], check=True)
    time.sleep(2)

    pyautogui.press("escape")
    # Numeric keypad keys work independently of the active keyboard layout.
    digit_keys = (0x52, 0x53, 0x54, 0x55, 0x56, 0x57, 0x58, 0x59, 0x5B, 0x5C)
    keypad_keys = {str(digit): key for digit, key in enumerate(digit_keys)}
    keypad_keys.update({".": 0x41, "*": 0x43, "+": 0x45, "/": 0x4B, "=": 0x4C, "-": 0x4E})
    for character in f"{expression}=":
        key = keypad_keys[character]
        CGEventPost(kCGHIDEventTap, CGEventCreateKeyboardEvent(None, key, True))
        CGEventPost(kCGHIDEventTap, CGEventCreateKeyboardEvent(None, key, False))
        time.sleep(0.2)


@tool
def open_calculator(expression: str) -> str:
    """Calculate two nonnegative decimal numbers with one operation (+, -, *, /) in macOS Calculator."""
    cleaned = expression.strip().replace("×", "*").replace("÷", "/").replace("−", "-")
    match = re.fullmatch(r"([0-9]{1,12}(?:\.[0-9]{1,8})?)\s*([+*/-])\s*([0-9]{1,12}(?:\.[0-9]{1,8})?)", cleaned)
    if match is None:
        return "Enter two nonnegative numbers and one operation, for example 25 * 4."
    left, symbol, right = match.groups()
    operations = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
    try:
        answer = operations[symbol](Decimal(left), Decimal(right))
    except (ZeroDivisionError, InvalidOperation):
        return "Division by zero is undefined."
    display_symbol = {"*": "×", "/": "÷"}.get(symbol, symbol)
    print(f"Calculator tool called: {left} {display_symbol} {right}", flush=True)
    enter_calculation(f"{left}{symbol}{right}")
    return format(answer.normalize(), "f")


model = ChatOllama(model="llama3.2:3b", temperature=0)
agent = create_agent(
    model=model,
    tools=[open_calculator],
    system_prompt="Always use open_calculator for arithmetic. Pass the expression, for example 25 * 4.",
)


if __name__ == "__main__":
    question = input("Ask the calculator agent: ")
    result = agent.invoke(
        {"messages": [{"role": "user", "content": question}]}
    )
    print(result["messages"][-1].content)
