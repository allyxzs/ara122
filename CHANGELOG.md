# Changelog

## 1.0.0 — 2026-12-16

- Lançamento do ARA 122 Probabilidade Intuitiva (família 1xx Fundamentos & Aprendizado).
- Núcleo: gerador pseudoaleatório com semente fixa (LCG, determinístico),
  simulação de moeda e dado com marcos de convergência, probabilidade
  exata de somas de dados (fração), combinação, binomial e tradução de
  risco para "1 em N" com exemplos reais (moeda, dado, chuva, sena).
- CLI `demo`, `simular` (cenário JSON), `moeda`, `dado`, `soma`, `risco`,
  `grafico`, `serve`, `--version`.
- Painel web local em 127.0.0.1:1220: preto, vidro, neon roxo, dado
  gigante como herói, slider de lançamentos e curva de convergência ao
  vivo (mesmo gerador do núcleo, em JS).
- API JSON: `GET /api/health`, `GET /api/demo`, `POST /api/simular`.
- Python só com biblioteca padrão, zero dependências.
