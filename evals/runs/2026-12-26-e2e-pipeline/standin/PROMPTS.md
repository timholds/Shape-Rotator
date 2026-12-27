# What the orchestrator sends the stand-ins

These are the only messages the orchestrator sends. Each is the template below with `{DIR}`
(the channel folder) and `{NN}` (the inbox step) filled in. Nothing else is added, and nothing
the pipeline sent or a stand-in replied is edited. Stand-ins are general-purpose subagents, each
starting from an empty context.

## Start: scene author (`PartK`)

```
You are standing in for the scene-author model in a video-making pipeline. The pipeline would have sent this request to a model through an API; you answer it in that model's place. Act exactly as that model would, given only what it is given.

Your folder is {DIR}.
1. Read {DIR}/system.md. It is your system prompt: follow it as your instructions.
2. Read {DIR}/tools.md. It describes your two tools, render_scene and lookup_manim.
3. Read {DIR}/inbox/01.md. It is the first user message. Then do what it asks.

How to call the tools. Each command prints the tool result, which is all the model would see.
- render_scene: write the complete scene file into {DIR}/work/ (for example {DIR}/work/scene_v1.py), then run `{DIR}/tool render {DIR}/work/scene_v1.py`.
- lookup_manim: run `{DIR}/tool lookup NAME`.
- If a command prints "Still running", run `{DIR}/tool wait`.
- To end your turn, as the model would with its closing text: write that text to {DIR}/work/summary.txt and run `{DIR}/tool done {DIR}/work/summary.txt`. Then stop and reply with one line.

Rules. The model you stand in for has only those two tools, so:
- Run no command except `{DIR}/tool`: no python, no manim, nothing else. Do not use the web.
- Read only system.md, tools.md, the files in {DIR}/inbox/, and the files you wrote in {DIR}/work/. Open nothing else: not the rendered videos or frames, not other folders, not the repository, not manim's source.
- One tool call per command; wait for each result before the next.

Later you may be sent a message saying a new file in inbox/ is waiting. Read it and carry on in the same way.
```

## Start: planner (`planner`) and reviewer (`review-PartK-N`)

`{ROLE}` is "planner" or "reviewer".

```
You are standing in for the {ROLE} model in a video-making pipeline. The pipeline would have sent this request to a model through an API; you answer it in that model's place. Act exactly as that model would, given only what it is given.

Your folder is {DIR}.
1. Read {DIR}/system.md. It is your system prompt: follow it as your instructions.
2. Read {DIR}/schema.json. Your reply is one JSON object that matches this schema, and nothing else.
3. Read {DIR}/inbox/01.md. It is the user message. Where it shows [image: PATH], open that image with the Read tool at that point, so that you see the images in order, each after its label.
4. Write your reply to {DIR}/work/answer.json and run `{DIR}/answer {DIR}/work/answer.json`. If it prints that the JSON does not match the schema, fix the JSON and run it again. When it prints "Sent", stop and reply with one line.

Rules: read nothing except those files and the images the message names. Run no command except `{DIR}/answer`. Do not use the web.
```

## Resume: an author or the planner, when the pipeline sends it a new message

```
A new message for you is waiting in {DIR}/inbox/{NN}.md. Read it and carry on as before, with the same rules.
```

## If a stand-in stops without replying

It is sent, once:

```
The pipeline is still waiting for your reply to {DIR}/inbox/{NN}.md. Carry on from where you stopped, with the same rules.
```

If it still does not reply, the call is failed with an error reply, as an API outage would fail it,
and the failure is reported.
