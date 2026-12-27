# Crossroad Community Pharmacy

A PySide6 + FastAPI backed GUI application for pharmaceutical management system.

## Overview

A closed source scalable pharmaceutical management system that supports role based endpoint access control, secure verification.

> Quick Start

1. In the **config** folder, in the package root, create a '.env' file, fill with 
    - db_main - The name of your db
    - db_username - The username of your db, defaults to 'root' if None
    - db_password - The passsword for your db

2. In your dedicated terminal, run the `make -f config/setup.mk` to start the application setup:
    - The setup creates a new venv environment
    - Installs all requirements

3. Run `main.py` to start the applicaion

## Tech Stack

| Component  | Description              | Version     | 
| :--------- | :----------------------- | :---------- |
| PySide6    | Application GUI FrontEnd | >= 6.12.0   |
| FastAPI    | Web Interface BackEnd    | >= 0.168.4  |
| SQLAlchemy | DB ORM                   | >= 2.1.10   |
| Uvicorn    | BackEnd Server App       | >= 0.58.0   |

