<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/network-dark.svg">
    <img src="./assets/readme/network-light.svg" width="100%" alt="Velat Dicleli, Applied AI Engineer. A transit map of an AI system: the retrieval, agents, models and platform lines meet at shared stations such as the vector index, LiteLLM, vLLM and Kubernetes.">
  </picture>
</p>

I design AI systems as one network. Retrieval, agents, models and the platform each have their own line, and the architecture is in how they connect. I'm based in Istanbul and work across all four, from fine-tuning a model to running it in production.

**[LinkedIn](https://www.linkedin.com/in/velat-dicleli-bba841224)** · **[Email](mailto:velatdicleli@gmail.com)** · **[Hugging Face](https://huggingface.co/VelatDicleli)**

## The four lines

### Retrieval

A RAG system can only answer from what it managed to read. I put fine-tuned OCR and vision-language models in front of the index, and give weak matches another route.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/retrieval-dark.svg">
    <img src="./assets/readme/retrieval-light.svg" width="100%" alt="Retrieval line: documents, read with OCR and VLMs, embed, index, retrieve, generate, answer. Weak matches go through web search.">
  </picture>
</p>

**Works with** Qdrant, Pinecone, FAISS, Weaviate, PostgreSQL, Redis

### Agents

One router, several specialists with narrow jobs, and tools behind a standard protocol. Output is checked before it reaches a user.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/agents-dark.svg">
    <img src="./assets/readme/agents-light.svg" width="100%" alt="Agents line: request, route with LangGraph, specialists in CrewAI, tools over MCP and n8n, check, respond with FastAPI. A failed check goes back to the specialist.">
  </picture>
</p>

**Works with** LangGraph, LangChain, CrewAI, MCP, n8n, FastAPI, TypeScript

### Models

I fine-tune open models for a specific task, compare every run, and serve the best one with vLLM. A gateway keeps the application independent of any single model or provider.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/models-dark.svg">
    <img src="./assets/readme/models-light.svg" width="100%" alt="Models line: dataset in DVC, fine-tune with QLoRA and PEFT, evaluate in Weights and Biases and MLflow, register, serve with vLLM, gateway with LiteLLM. A run that is not better is trained again.">
  </picture>
</p>

**Works with** PyTorch, Hugging Face Transformers, QLoRA, PEFT, vLLM, LiteLLM, YOLO, Vision Transformers, MLflow, DVC, Weights & Biases

### Platform

The cluster, the releases and the model servers all live in git, so every change has a history and a way back.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/readme/platform-dark.svg">
    <img src="./assets/readme/platform-light.svg" width="100%" alt="Platform line: git push, build in GitHub Actions, release with Helm, sync with Argo CD, run on Kubernetes, host on Azure with Terraform. A bad release is undone with git revert.">
  </picture>
</p>

**Works with** Docker, Kubernetes, Helm, Argo CD, Terraform, GitHub Actions, Microsoft Azure

## Experience

**AI Engineer, Orbina AI** · Nov 2025 to Mar 2026
- Fine-tuned PaddleOCR-VL, DeepSeek OCR and LightOnOCR-2 for better accuracy and reliability on specific tasks
- Ran multimodal models at high throughput with vLLM and integrated them into production applications
- Orchestrated several LLM providers with LiteLLM and built RAG workflows with n8n, Qdrant and Pinecone

**Network Intern, Türk Telekom** · Aug to Sep 2024
- Built a computer vision system that classifies server rack hardware cards and connected it to a mobile app

**Computer Vision Intern, Istanbul Information and Smart City Technologies** · Aug to Sep 2023
- Built real-time vehicle counting, speed detection and license plate recognition with YOLO, OpenCV and EasyOCR

**Software Engineering, Bandırma Onyedi Eylül University** · 2021 to 2025 · GPA 3.27 / 4.00
