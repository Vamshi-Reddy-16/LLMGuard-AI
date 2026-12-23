# Privacy boundaries

Prompts, retrieved context, agent messages, tool arguments and tool outputs are
untrusted. DLP evidence stores only category, rule and offsets by default. Raw
content retention remains controlled by the existing local retention settings.
Logs and operational metrics do not include raw content, credentials or
authorization headers.
