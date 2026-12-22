# Privacy policy

Xoppi is software you install and run yourself, on your own computer or server. It is made by Tamratdoi studio and built on Javis OS (MIT license). There is no Xoppi cloud service and no Xoppi account. Neither Tamratdoi studio nor the author of Javis OS receives your notes, your chats, your files, your settings or anything about how you use the app.

**This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it.** On its own it only downloads public files, listed below.

## What stays on your machine

Everything Xoppi stores: your brain (notes, memory, wiki), chat history, settings, connection tokens and API keys. They live in the install folder (`Xoppi` in your user folder for the Windows installer). API keys and tokens are encrypted in `settings.json` with a key that stays on that machine.

No analytics, no crash reports, no advertising identifiers.

## No install count

Javis OS sends its author a small daily message that counts installs. **Xoppi does not.** The address is empty in Xoppi, so nothing is sent and no file is written for it (`server/xoppi.py`, `server/install_ping.py`).

## What Xoppi downloads on its own

These requests carry no information about you or your data. As with any download, the server sees your IP address.

- **Xoppi's release repository** (`github.com/Mrxoppi/xoppi-release`): soon after Xoppi starts and then every six hours, to see whether a new version is out. When you press **Update**, the new version comes from there.
- **The Store catalog** (`git.javisos.com`, run by the author of Javis OS): the public list of add-ons, at most once every six hours while you have Xoppi open. An add-on is downloaded only when you install it. The Zalo connection also gets its program from that address, when you set it up.
- **PyPI** (`pypi.org`): the latest version number of the Claude Agent SDK.

Xoppi itself is updated only when you press **Update**. The AI command-line tools are different: once a day Xoppi runs the vendor's own update command for Claude Code and Antigravity CLI, and takes a newer Claude Agent SDK from PyPI, so that new models and security fixes arrive. The Claude part has a switch on the Models page (or `JAVIS_CLAUDE_AUTO_UPDATE=0`); `JAVIS_AGY_AUTO_UPDATE=0` turns the Antigravity part off.

## What is sent because you asked

Xoppi is a tool for talking to AI models and to the services you connect. When you use those features, the data they need goes to the service **you** chose, under that service's own privacy policy:

- **The AI brain you pick on the Models page** (Anthropic, OpenAI, Google, xAI, OpenRouter, Groq, DeepSeek, Ollama and others) receives the messages you send it, together with the context Xoppi attaches: the files, notes and tool results that the conversation needs.
- **Connections you add** (Telegram, Zalo, Slack, Discord, Google, Meta, a POS, any MCP server) exchange data with that service when you or a job you scheduled uses them.
- **Web search and web pages** the AI opens at your request are fetched from the sites concerned.
- **Voice** features send audio or text to the speech service you selected.
- **GitHub backup**, when you turn it on, pushes your brain to the private repository you name.
- **GitHub sign-in**, when you connect it, uses the Javis OS GitHub App. The app can act only on the repositories you install it on. There it has read and write access to nearly every repository permission: code, pull requests, issues, Actions and workflows, checks, secrets, webhooks, deployments, Pages, packages and more. It has no Administration access, so it cannot delete a repository or change its settings, and it asks for nothing on your account or organization. The access token stays on your Xoppi; it is not sent to Tamratdoi studio or to the Javis OS project. You can narrow the repositories or remove the app at any time on GitHub under Settings, Applications.

Nothing in this list happens until you configure it.

## Software the installer adds

The Windows installer downloads Xoppi from GitHub and installs Git, Python, Node.js and the Microsoft Visual C++ runtime if they are missing. It also installs four AI command-line tools (an option you can untick) from their vendors: Claude Code (Anthropic), Codex (OpenAI), Antigravity CLI (Google) and Grok Build (xAI). Those are separate products with their own terms and privacy policies. Xoppi does not control what they send to their vendors.

## People who talk to your bots

If you run Xoppi as a chatbot for your own customers (Telegram, Zalo, Messenger and so on), their messages are stored on **your** machine and you are responsible for them towards those people.

## Questions

Open an issue at <https://github.com/Mrxoppi/xoppi-release/issues>. Do not put passwords, keys or private data in an issue: it is public.
