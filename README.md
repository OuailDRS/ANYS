# Annys - Assistant Vocal pour le Bien-etre Mental

> **ASR NVIDIA Nemotron · LLM Nebius · TTS Hugging Face · FastAPI + React**

Annys est un assistant vocal intelligent qui ecoute le patient (francais/anglais),
transcrit sa parole via le modele NVIDIA Nemotron ASR, analyse le contenu via un
LLM heberge sur Nebius, et repond avec une voix synthetique bienveillante.
Le systeme conserve un historique des conversations et utilise un modele
de resume pour la memoire long-terme.

## Architecture

```
🎤 Patient parle (FR/EN)
   --> ASR (NVIDIA Nemotron 3.5 ASR 0.6B) --> Texte transcrit
   --> LLM (Nebius API - Nemotron-3-Nano-Omni) --> Reponse bienveillante
   --> Memory (BART summarizer + SQLite) --> Contexte conserve
   --> TTS (Hugging Face - Bark/MMS) --> Reponse vocale
```

## Demarrage Rapide

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scriptsctivate  # Windows
pip install -r requirements.txt
copy .env.example .env   # Editer NEBIUS_API_KEY
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Le frontend sera disponible sur **http://localhost:5173**.
Le proxy Vite redirige les appels /api/* vers le backend (port 8000).

## API Endpoints

| Methode | Endpoint | Description |
|---------|----------|-------------|
| GET | /health | Statut du service |
| POST | /api/chat/voice | Chat vocal (multipart audio) |
| POST | /api/chat/text | Chat textuel |
| GET | /api/memory/history | Historique utilisateur |
| DELETE | /api/memory/session | Supprimer une session |
| POST | /api/memory/summarize | Declencher le resume |

## Stack Technique

| Couche | Technologie |
|--------|-------------|
| **ASR** | NVIDIA Nemotron 3.5 ASR 0.6B (HF) |
| **LLM** | Nebius API - Nemotron-3-Nano-Omni |
| **Memory** | SQLite + BART Summarizer (HF) |
| **TTS** | Bark-small / MMS-TTS (HF) |
| **API** | FastAPI + Uvicorn |
| **Frontend** | Vite + React 19 + TypeScript |

## Tests

```bash
cd backend
python -m pytest ../tests/ -v
```

## Variables d'environnement

- NEBIUS_API_KEY: Cle API pour le LLM Nebius (obligatoire)
- ASR_MODEL_NAME: Modele ASR HF (defaut: nvidia/nemotron-3.5-asr-streaming-0.6b)
- SUMMARIZER_MODEL_NAME: Modele de resume (defaut: facebook/bart-large-cnn)
- TTS_MODEL_NAME: Modele TTS (defaut: suno/bark-small)

## Structure du Projet

```
ANNSY/
+-- backend/                  # API FastAPI
|   +-- main.py              # Point d'entree
|   +-- api/                 # Routes API
|   +-- asr/                 # Speech-to-Text (Nemotron)
|   +-- llm/                 # LLM (Nebius)
|   +-- memory/              # Memoire + Summarization
|   +-- tts/                 # Text-to-Speech
|   +-- models/              # Schemas Pydantic
|   +-- database/            # SQLite
+-- frontend/                # React + Vite
|   +-- src/pages/           # Pages
|   +-- src/components/      # Composants
|   +-- src/services/        # API client
|   +-- src/hooks/           # Hooks React
+-- tests/                   # Tests unitaires
+-- scripts/                 # Utilitaires
+-- docs/                    # Documentation
```

> **Projet Annys** - Un assistant vocal bienveillant pour la sante mentale, propulse par NVIDIA Nemotron & Nebius.