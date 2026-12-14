# Project Architecture

```
DomainIntel
├── backend
│   ├── app
│   │   ├── __pycache__
│   │   │   ├── __init__.cpython-312.pyc
│   │   │   ├── auth.cpython-312.pyc
│   │   │   ├── authentication.cpython-312.pyc
│   │   │   ├── config.cpython-312.pyc
│   │   │   └── main.cpython-312.pyc
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── authentication.py
│   │   ├── config.py
│   │   └── main.py
│   ├── migrations
│   │   ├── 001_auth.sql
│   │   ├── 002_native_auth.sql
│   │   └── 003_investigations.sql
│   ├── tests
│   │   ├── __pycache__
│   │   │   ├── test_investigations.cpython-312-pytest-8.3.4.pyc
│   │   │   ├── test_main.cpython-312-pytest-8.3.4.pyc
│   │   │   ├── test_main.cpython-312-pytest-8.4.2.pyc
│   │   │   └── test_postgres_integration.cpython-312-pytest-8.3.4.pyc
│   │   ├── test_investigations.py
│   │   ├── test_main.py
│   │   └── test_postgres_integration.py
│   └── requirements.txt
├── frontend
│   ├── src
│   │   ├── auth
│   │   │   ├── AuthContext.tsx
│   │   │   └── LoginPage.tsx
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   ├── styles.css
│   │   ├── styles.css.d.ts
│   │   └── vite-env.d.ts
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── postcss.config.js
│   ├── tailwind.config.js
│   ├── tsconfig.app.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   ├── tsconfig.tsbuildinfo
│   └── vite.config.ts
├── package-lock.json
├── package.json
└── README.md
```
