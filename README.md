Dockerized Research Search Backend

Project Goal
The goal of this project is to build a Docerized backend service that allows users to search real academic papers from arXiv through REST API.

A reviewer should be able to :
Clone the repository
Run a single Docker Compose command
Query a FastAPI endpoint to search arXiv paper metadata stored in PostgreSQL

This project is designed to demonstrate:
Backend system design
API development with FastAPI
Database Integration with PostgreSQL
Reproducible environments using Docker

System Architecture
The system is composed of three main components:

API Service - 
Build using FastAPI
Exposes endpoints for:
Health checks
Retrieving paper metadata
Searching papers by keyword
Acts as the interface between users and the database

Database - 
PostgreSQL is used for persistent storage
Stores paper metadata including:
Title
Abstract
Authors
Publication date

Ingestion Pipeline - 
A standalone Python script
Fetches paper metedata from the arXiv API
Pasrses and insters metadata into PostgreSQL
Runs indpendently from the API service

Data FLow - 
The ingestion script fetches metadata from the arXiv API
Parsed data is stored in PostgreSQL
FastAPI queries PostgreSQL for metadata
Users retrieve results via API endpoints

The system is containerized using Docker Compose, allowing all services to be started together in a reproducible environment.

