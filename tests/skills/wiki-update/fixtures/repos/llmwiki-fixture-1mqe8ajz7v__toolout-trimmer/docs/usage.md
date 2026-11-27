# Using toolout-trimmer

A long tool result (a search, a file listing, a test log) can fill an agent's context window and push out the
plan and notes the agent still needs. `trim_output(text, max_chars)` keeps the head and the tail of such a result
and replaces the middle with a line saying how many characters were cut. `trim_tool_results(messages, max_chars)`
applies it to every message with the role `tool` in the agent's history and leaves the model's own messages as they were.

The head matters because most tools put their summary first, and the tail because errors and totals come last.
Nothing is written to disk and the cut text is not kept: an agent that needs the middle has to run the tool again
with a narrower request.
