# System prompts

The system prompt of a language-model agent states the goal, the rules the agent must keep, and how it should report back. Put the goal in the first lines, because the model weighs the start of its context most. State rules as things to do, not as a list of things to avoid. Name the tools the agent has only if the tool descriptions do not already do it. Leave out background the agent will never need: every extra paragraph is read again on every step of every run, and it competes with the plan for the model's attention.
