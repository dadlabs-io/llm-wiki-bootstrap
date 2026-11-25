# Tool descriptions

A language model chooses a tool from its name and its description, so the description is the tool's interface. Say what the tool does in the first sentence, then when to use it and when not to. Give each argument one line with its meaning and an example value. Say what the tool returns and what an error looks like, so the agent can tell a failed call from an empty answer. If two tools overlap, say in both descriptions which one to prefer; otherwise the agent will alternate between them.
