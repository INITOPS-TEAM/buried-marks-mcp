# Buried Marks - AI Moderation MCP Server

## Overview
This repository contains the Model Context Protocol (MCP) server for the **Buried Marks** web application.

The microservice acts as an intelligent proxy between our Django Admin Backend and the Google Gemini Generative AI. It empowers the AI Agent to autonomously fetch unverified map markers from our internal database, analyze their context against strict game-world guidelines (radiation, survival, ruins), and flag policy violations (spam, ads, real-world personal data).

## System Architecture
The AI Moderation flow operates as follows:
- **Architect (Admin) ->** Sends a natural language prompt via the Vue.js frontend.
- **Django Backend ->** Forwards the prompt to this MCP Server.
- **MCP Server ->** Communicates with **Gemini 2.5 Flash** using automatic function calling.
- **AI Agent ->** Triggers the `get_latest_marks` tool, passing the requested limit.
- **MCP Server ->** Calls the internal **Map Service** API, which queries its database and returns the unverified marker data
- **AI Agent ->** Analyzes the data and returns a structured JSON report.


## Configuration
The application relies on environment. For local development, create a `.env` file based on `.env.example`
- Set up a virtual environment: python -m venv .venv && source .venv/bin/activate
- Install dependencies: pip install -r requirements.txt
- Run the server via Uvicorn: uvicorn main:app --host 0.0.0.0 --port 8080 --reload
