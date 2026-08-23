# 🔍 AI Research Assistant

An autonomous AI agent that researches any topic on the web, reads sources, and writes a cited report — built with **LangChain**, **LangGraph**, and **OpenAI**.

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.3-green.svg)
![LangGraph](https://img.shields.io/badge/LangGraph-0.2-orange.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
[![CI Status](https://github.com/YOUR_USERNAME/ai-research-assistant/actions/workflows/ci.yml/badge.svg)](https://github.com/navneettomar11/ai-research-assistant/actions/workflows/ci.yml)

---

## ✨ Features

- 🌐 **Web search** powered by DuckDuckGo
- 📄 **Web scraping** to read full articles
- 💰 **Crypto price lookup** via the CoinGecko API
- 🤖 **Autonomous reasoning** — decides when to search, read, and write
- 📝 **Cited reports** with source URLs
- 🔄 **Looping agent** built with LangGraph state machine
- 💾 **Export reports** to markdown files
- ⚡ **CLI + Python API**

---

## 🏗️ Architecture
    ┌─────────┐
    │  User   │
    └────┬────�
         ↓
    ┌─────────┐         ┌──────────────┐
    │  Agent  │ ←──────→│  Tool Node   │
    │ (LLM)   │         │ - search     │
    └────┬────┘         │ - scrape     │
         │              │ - word_count │
         ↓              │ - crypto     │
    ┌─────────┐         └──────────────┘
    │  Report │
    └─────────┘

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

