# Gemini CLI lab preparation

## Verified setup

Gemini CLI reported the course-pinned version `0.64.0`. Its initial run
requested authentication. The lab's `gemini-3.5-flash-lite` session requires
an authenticated Gemini account or API key. There is no session timeline,
captured prompt, token-growth chart, or model-produced commit for this run.

The course starter's baseline pytest run reported 12 passing and two
failing tests. The two failures were a duplicate cart item's quantity and
the total when its quantity affected a fixed discount. These were baseline
results from the starter before the required Gemini session.

## Source analysis for Part III

The pinned `replace` declaration requires the string fields `file_path`,
`instruction`, `old_string`, and `new_string`. The file path identifies
the target, the instruction explains the change's intent, the old string
anchors the edit to existing content, and the new string supplies the
replacement. Its optional Boolean `allow_multiple` changes the default
single-match behavior. The description's instruction to supply exact
replacement text prevents placeholders from being written into the file.
Exact matching checks that the surrounding code still matches the model's
view and limits the amount of file content a localized edit must rewrite.
[Gemini 3 tool declaration](https://github.com/google-gemini/gemini-cli/blob/v0.64.0/packages/core/src/tools/definitions/model-family-sets/gemini-3.ts#L356)
· [Edit implementation](https://github.com/google-gemini/gemini-cli/blob/v0.64.0/packages/core/src/tools/edit.ts)

The shell declaration requires a string `command`. Optional `description`
shows the operator its intent, `dir_path` sets the working directory,
`is_background` requests a background process, and integer `delay_ms`
sets the startup wait for such a process. With tool sandboxing enabled,
the declaration adds `additional_permissions` for a scoped permission
request. The interactive shell description points callers to the explicit
background option to prevent waiting on a long-running command or losing
track of the subprocess. A successful shell call reports process output,
which the model must interpret before claiming the command had its intended
effect.
[Parameter names](https://github.com/google-gemini/gemini-cli/blob/v0.64.0/packages/core/src/tools/definitions/base-declarations.ts)
· [Shell declaration](https://github.com/google-gemini/gemini-cli/blob/v0.64.0/packages/core/src/tools/definitions/dynamic-declaration-helpers.ts#L85)

The legacy `replace` description explicitly asks for a read before editing,
gives a minimum context length, and supplies examples of useful
instructions. The Gemini 3 version keeps exact matching and meaningful
surrounding context while using fewer repeated instructions. One plausible
reason is to spend fewer prompt tokens on constraints the newer model can
follow from a shorter description. This explanation is an inference from
the source.
[Legacy tool declaration](https://github.com/google-gemini/gemini-cli/blob/v0.64.0/packages/core/src/tools/definitions/model-family-sets/default-legacy.ts#L349)
