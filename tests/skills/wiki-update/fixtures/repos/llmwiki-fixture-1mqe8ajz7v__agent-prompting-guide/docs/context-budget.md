# Context budget

The context window of an agent holds the system prompt, the plan, the tool results and the chat so far. Tool results grow fastest. Trim a result to the part the next step needs before it goes back into the context, and say how much was cut so the agent knows more exists. Keep the plan and the current step in a fixed place at the top, and drop the oldest tool results first when the window fills. A long run is easier to resume when the agent keeps a short handoff file instead of rereading its whole history.
