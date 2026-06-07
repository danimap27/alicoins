# Frontend Alicoins

> **MVP**: HTML estático + JS plano (sin build step). En Fase 2 podemos migrar
> a Flutter Web (consistencia con CrossWorks) o React/Next.

## Dev

```bash
cd web
python3 -m http.server 8080
# Abrir http://localhost:8080
```

El frontend habla con el backend en `http://localhost:8000`. Si lo sirves
desde otro origen, ajusta `API_BASE` en `app.js`.

## Estructura

```
frontend/
├── web/
│   ├── index.html      # landing + form
│   ├── app.js          # lógica de fetch + render
│   ├── styles.css      # (opcional) estilos extra
│   └── assets/
└── README.md
```
