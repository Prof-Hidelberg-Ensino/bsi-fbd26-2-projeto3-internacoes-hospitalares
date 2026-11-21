"""Código Python do pipeline de dados de internações hospitalares.

O processamento começa em ``preparation`` (DBC → DBF → CSV). Em seguida,
``database`` importa os CSVs RD no staging e distribui os campos nas tabelas
relacionais com os catálogos e dados municipais de ``reference``. Consultas e
análises posteriores são executadas manualmente no MySQL.
"""
