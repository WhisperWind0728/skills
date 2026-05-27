---
name: hermes-openai-image-generation
description: Configure Hermes Agent to expose an OpenAI Images API-backed image_generate tool, overriding the built-in FAL/FLUX implementation so magazine-web-ppt and other image-generation workflows can use gpt-image-2.
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [hermes, tools, image-generation, openai, gpt-image-2]
    related_skills: [hermes-agent, magazine-web-ppt]
---

# Hermes OpenAI Image Generation

Use this skill when the user wants Hermes to generate images with OpenAI image models such as `gpt-image-2`, especially when a skill (for example `magazine-web-ppt`) mentions Codex image generation but the current Hermes session does not expose an image generation tool.

## Key finding

Hermes may already have an `image_gen` toolset and an `image_generate` tool name, but the stock implementation can be FAL.ai/FLUX-based rather than OpenAI-backed. Tool exposure is gated by the tool's `check_fn`; if credentials or SDK dependencies are missing, the tool simply does not appear in the model tool schema.

In the Hermes WebUI container investigated here:

- Runtime package path: `/app/venv/lib/python3.12/site-packages/`
- Hermes source tree: `~/.hermes/hermes-agent/`
- Stock tool: `tools/image_generation_tool.py`
- Stock toolset: `image_gen`
- Stock model: FAL.ai `fal-ai/flux-2-pro` + Clarity Upscaler
- OpenAI Codex OAuth for chat does **not** automatically provide an `OPENAI_API_KEY` for Images API.

## Diagnostic checklist

Run these checks before modifying anything:

```bash
python3 - <<'PY'
import os, importlib.util
for k in ['OPENAI_API_KEY','OPENAI_IMAGE_MODEL','FAL_KEY']:
    print(k, 'set' if os.getenv(k) else 'not set')
for m in ['openai','fal_client','tools.image_generation_tool','toolsets']:
    print(m, bool(importlib.util.find_spec(m)))
PY

python3 - <<'PY'
from pathlib import Path
for p in [Path.home()/'.hermes/config.yaml', Path.home()/'.hermes/.env', Path('/app/venv/lib/python3.12/site-packages/model_tools.py')]:
    print(p, p.exists())
PY
```

If available, verify tool schema exposure with a temporary fake key (do not call the API):

```bash
OPENAI_API_KEY=sk-test /app/venv/bin/python - <<'PY'
from model_tools import get_tool_definitions
print([t['function']['name'] for t in get_tool_definitions(['image_gen'], quiet_mode=True)])
PY
```

## Implementation approach: override `image_generate`

Create a new tool module that registers the same public tool name, `image_generate`, in the `image_gen` toolset. Import it **after** the built-in `tools.image_generation_tool` inside `model_tools._discover_tools()`, so it overwrites the stock registry entry.

Recommended runtime file:

```text
/app/venv/lib/python3.12/site-packages/tools/openai_image_generation_tool.py
```

Also mirror it to source if present:

```text
~/.hermes/hermes-agent/tools/openai_image_generation_tool.py
```

Then patch both `model_tools.py` files when present:

```python
_modules = [
    ...
    "tools.image_generation_tool",
    "tools.openai_image_generation_tool",  # import after stock tool to override image_generate
    ...
]
```

### Minimal tool skeleton

```python
import base64, json, os, re, uuid, datetime as dt
from pathlib import Path
from urllib.request import urlopen
from tools.registry import registry, tool_error

DEFAULT_OPENAI_IMAGE_MODEL = os.getenv('OPENAI_IMAGE_MODEL', 'gpt-image-2')
ASPECT_TO_SIZE = {
    'landscape': os.getenv('OPENAI_IMAGE_SIZE_LANDSCAPE', '1536x1024'),
    'square': os.getenv('OPENAI_IMAGE_SIZE_SQUARE', '1024x1024'),
    'portrait': os.getenv('OPENAI_IMAGE_SIZE_PORTRAIT', '1024x1536'),
}

def _api_key():
    return os.getenv('OPENAI_API_KEY') or os.getenv('VOICE_TOOLS_OPENAI_KEY')

def check_openai_image_requirements():
    if not _api_key():
        return False
    try:
        import openai
        return True
    except Exception:
        return False

def _output_dir():
    base = Path(os.getenv('HERMES_HOME', str(Path.home() / '.hermes')))
    out = base / 'generated-images'
    out.mkdir(parents=True, exist_ok=True)
    return out

def _slug(s):
    s = re.sub(r'[^\w\u4e00-\u9fff-]+', '-', s, flags=re.UNICODE).strip('-')
    return (s[:48] or 'image')

def _save(data, prompt, ext='png'):
    p = _output_dir() / f"{dt.datetime.now():%Y%m%d_%H%M%S}_{_slug(prompt)}_{uuid.uuid4().hex[:8]}.{ext}"
    p.write_bytes(data)
    return str(p)

def openai_image_generate_tool(prompt, aspect_ratio='landscape'):
    if not prompt or not prompt.strip():
        return tool_error('prompt is required')
    if not _api_key():
        return json.dumps({'success': False, 'image': None, 'error': 'OPENAI_API_KEY is not set'}, ensure_ascii=False)
    from openai import OpenAI
    model = os.getenv('OPENAI_IMAGE_MODEL', DEFAULT_OPENAI_IMAGE_MODEL)
    aspect = aspect_ratio if aspect_ratio in ASPECT_TO_SIZE else 'landscape'
    size = ASPECT_TO_SIZE[aspect]
    kwargs = {'api_key': _api_key()}
    if os.getenv('OPENAI_BASE_URL'):
        kwargs['base_url'] = os.getenv('OPENAI_BASE_URL')
    client = OpenAI(**kwargs)
    try:
        resp = client.images.generate(model=model, prompt=prompt.strip(), size=size, n=1)
        item = resp.data[0]
        if getattr(item, 'b64_json', None):
            path = _save(base64.b64decode(item.b64_json), prompt, 'png')
        elif getattr(item, 'url', None):
            with urlopen(item.url, timeout=120) as r:
                path = _save(r.read(), prompt, 'png')
        else:
            raise RuntimeError('response contained neither b64_json nor url')
        return json.dumps({'success': True, 'image': path, 'media': f'MEDIA:{path}', 'model': model, 'size': size}, ensure_ascii=False)
    except Exception as e:
        return json.dumps({'success': False, 'image': None, 'model': model, 'size': size, 'error': str(e), 'error_type': type(e).__name__}, ensure_ascii=False)

SCHEMA = {
    'name': 'image_generate',
    'description': 'Generate an image from a text prompt using OpenAI Images API (default model: gpt-image-2). Saves image locally and returns a MEDIA path.',
    'parameters': {
        'type': 'object',
        'properties': {
            'prompt': {'type': 'string', 'description': 'Detailed description of the desired image.'},
            'aspect_ratio': {'type': 'string', 'enum': ['landscape','square','portrait'], 'default': 'landscape'},
        },
        'required': ['prompt'],
    },
}

def _handle(args, **kw):
    return openai_image_generate_tool(args.get('prompt',''), args.get('aspect_ratio','landscape'))

registry.register(
    name='image_generate',
    toolset='image_gen',
    schema=SCHEMA,
    handler=_handle,
    check_fn=check_openai_image_requirements,
    requires_env=['OPENAI_API_KEY'],
    is_async=False,
    emoji='🎨',
)
```

## Configuration

Add non-secret defaults and the real credential to `~/.hermes/.env`:

```env
OPENAI_IMAGE_MODEL=gpt-image-2
OPENAI_API_KEY=sk-...
```

Optional size overrides:

```env
OPENAI_IMAGE_SIZE_LANDSCAPE=1536x1024
OPENAI_IMAGE_SIZE_SQUARE=1024x1024
OPENAI_IMAGE_SIZE_PORTRAIT=1024x1536
```

Do not print or store the API key in memory or skill files.

## Verification

1. Check schema exposure without generating an image:

```bash
OPENAI_API_KEY=sk-test /app/venv/bin/python - <<'PY'
from model_tools import get_tool_definitions
schemas = get_tool_definitions(['image_gen'], quiet_mode=True)
print([s['function']['name'] for s in schemas])
print(schemas[0]['function']['description'])
PY
```

Expected: `['image_generate']` and a description mentioning OpenAI Images API / `gpt-image-2`.

2. After adding the real key, restart Hermes WebUI/gateway or start a fresh session/reset so tool schemas are rebuilt. Tool changes do not reliably appear mid-session because Hermes preserves prompt/tool schema caching.

3. Only after restart, ask for a small test image. The tool should return JSON including:

```json
{"success": true, "image": "/.../generated-images/...png", "media": "MEDIA:/...png"}
```

## Pitfalls

- Codex OAuth (`openai-codex`) for chat is not the same as an OpenAI Images API key. It may let Codex product generate images, but Hermes needs an API key or explicit image-generation tool bridge.
- The built-in Hermes image tool can be present in source but invisible to the model if its `check_fn` fails.
- If the runtime path is `/app/venv/...`, patching only `~/.hermes/hermes-agent/...` may not affect the running WebUI until the package/source deployment is rebuilt or restarted.
- If `gpt-image-2` is not enabled for the account, the OpenAI API will return a model/access error. Try `gpt-image-1` or the currently enabled image model as `OPENAI_IMAGE_MODEL`.
- Avoid generating images just to verify schema exposure; test tool availability first with a fake key and `get_tool_definitions()`.
