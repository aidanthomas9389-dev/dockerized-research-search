# Dockerized Research Search Backend

## Project Goal

The goal of this project is to build a Dockerized backend service that allows users to search real academic papers from **arXiv** through a REST API.

A reviewer should be able to:

- Clone the repository
- Run a single Docker Compose command
- Query a FastAPI endpoint to search real arXiv paper metadata stored in PostgreSQL

This project is designed to demonstrate:

- Backend system design
- API development with FastAPI
- Database integration with PostgreSQL
- Reproducible environments using Docker

## System Architecture

The system is composed of three main components:

### API Service

- Built using **FastAPI**
- Exposes endpoints for:
  - Health checks
  - Retrieving paper metadata
  - Searching papers by keyword
- Acts as the interface between users and the database

### Database

- **PostgreSQL** is used for persistent storage
- Stores paper metadata including:
  - Title
  - Abstract
  - Authors
  - Publication date

### Ingestion Pipeline

- A standalone Python script
- Fetches paper metadata from the **arXiv API**
- Parses and inserts metadata into PostgreSQL
- Runs independently from the API service

## Data Flow

1. The ingestion script fetches metadata from the arXiv API
2. Parsed data is stored in PostgreSQL
3. FastAPI queries PostgreSQL for metadata
4. Users retrieve results via API endpoints

## Containerization

- The system is containerized using **Docker Compose**
- All services can be started together in a reproducible environment

