"""Builds the tool tiles in assets/tools/: one logo and name per tile, all in one style.

Run: pip install fonttools playwright && python scripts/tiles.py
Logos come from Simple Icons, Lobe Icons, Devicon and the projects' GitHub avatars.
"""
import base64
import re
from html import escape
from pathlib import Path
from urllib.request import urlopen

from draw import Board

OUT = Path(__file__).resolve().parent.parent / "assets/tools"
SI = "https://cdn.jsdelivr.net/npm/simple-icons@15/icons/{}.svg"
LOBE = "https://cdn.jsdelivr.net/npm/@lobehub/icons-static-svg@1/icons/{}.svg"
DEV = "https://cdn.jsdelivr.net/gh/devicons/devicon@v2.16.0/icons/{0}/{0}-original.svg"
AVATAR = "https://github.com/{}.png?size=160"
WHITE = "#F2F5F9"

# file: (name, source, icon, color). No color keeps the logo's own colors.
TILES = {
    "pytorch": ("PyTorch", SI, "pytorch", "#EE4C2C"), "huggingface": ("Hugging Face", LOBE, "huggingface-color", None),
    "yolo": ("YOLO", SI, "yolo", "#00FFFF"), "opencv": ("OpenCV", SI, "opencv", "#7C6CFF"),
    "paddleocr": ("PaddleOCR", SI, "paddlepaddle", "#4C7DFF"), "deepseek": ("DeepSeek OCR", LOBE, "deepseek-color", None),
    "langchain": ("LangChain", SI, "langchain", "#4FB39A"), "langgraph": ("LangGraph", SI, "langgraph", "#4FB39A"),
    "crewai": ("CrewAI", SI, "crewai", "#FF5A50"), "mcp": ("MCP", SI, "modelcontextprotocol", WHITE), "n8n": ("n8n", SI, "n8n", "#EA4B71"),
    "qdrant": ("Qdrant", AVATAR, "qdrant", None), "pinecone": ("Pinecone", AVATAR, "pinecone-io", None),
    "weaviate": ("Weaviate", AVATAR, "weaviate", None), "faiss": ("FAISS", LOBE, "meta-color", None),
    "vllm": ("vLLM", LOBE, "vllm-color", None), "litellm": ("LiteLLM", AVATAR, "BerriAI", None), "fastapi": ("FastAPI", SI, "fastapi", "#12B5A0"),
    "mlflow": ("MLflow", SI, "mlflow", "#38A5EE"), "dvc": ("DVC", SI, "dvc", "#2FB8D6"), "wandb": ("W&B", SI, "weightsandbiases", "#FFBE00"),
    "docker": ("Docker", SI, "docker", "#2496ED"), "kubernetes": ("Kubernetes", SI, "kubernetes", "#5B8DEF"), "helm": ("Helm", SI, "helm", "#7FA8D9"),
    "argocd": ("Argo CD", SI, "argo", "#EF7B4D"), "githubactions": ("GitHub Actions", SI, "githubactions", "#4C9BFF"),
    "terraform": ("Terraform", SI, "terraform", "#9A6BF0"), "azure": ("Azure", LOBE, "azure-color", None), "gcp": ("Google Cloud", DEV, "googlecloud", None),
    "python": ("Python", DEV, "python", None), "typescript": ("TypeScript", SI, "typescript", "#3C8AE0"), "go": ("Go", SI, "go", "#19BFE6"),
    "postgresql": ("PostgreSQL", SI, "postgresql", "#6C9BD9"), "redis": ("Redis", SI, "redis", "#FF5A4F"),
}


def tile(name, source, icon, color):
    b = Board("dark", 120, 120, escape(name), f"{escape(name)} logo")
    data = urlopen(source.format(icon), timeout=30).read()
    if source == AVATAR:
        uri = "data:image/png;base64," + base64.b64encode(data).decode()
        b.add(f'<clipPath id="c"><rect x="36" y="18" width="48" height="48" rx="10"/></clipPath><image href="{uri}" x="36" y="18" width="48" height="48" clip-path="url(#c)"/>')
    else:
        svg = data.decode()
        box = re.search(r'viewBox="([^"]+)"', svg).group(1)
        body = re.sub(r"<title>.*?</title>", "", svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")], flags=re.S)
        b.add(f'<svg x="37" y="19" width="46" height="46" viewBox="{box}"{f" fill={chr(34)}{color}{chr(34)}" if color else ""}>{body}</svg>')
    b.text(60, 98, name, 15, "s", "ink", "middle")
    if b.width(name, 15, "s") > 110:
        print("tight:", name)
    return re.sub(r"<style>.*?</style>\n", "", b.render())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    raster = []
    for file, spec in TILES.items():
        svg = tile(*spec)
        if spec[1] == AVATAR:
            raster.append((file, svg))
        else:
            (OUT / f"{file}.svg").write_text(svg, encoding="utf-8", newline="\n")
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 120, "height": 120}, device_scale_factor=3)
        for file, svg in raster:
            page.set_content(f"<style>body{{margin:0}}svg{{display:block}}</style>{svg}")
            page.wait_for_timeout(300)
            page.screenshot(path=str(OUT / f"{file}.png"), omit_background=True)
        browser.close()
    print(len(TILES), "tiles")
