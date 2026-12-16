<p align="center"><img src="assets/demo.gif" alt="ARA 122 em ação: a frequência de caras convergindo para 50%" width="880"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 122" width="96"></p>

# ARA 122 · Probabilidade Intuitiva

> **A moeda não tem memória; a frequência é que converge.**

Chance e risco explicados com exemplos reais: simule 100 mil jogadas de
moeda, veja a frequência assentar nos 50% sem a moeda "compensar" nada,
traduza qualquer porcentagem para **"1 em N"** e descubra por que 30% de
chuva não é "provavelmente não".

Família **1xx Fundamentos & Aprendizado** dos agentes ARA. Local e
privado: roda só na sua máquina, em `127.0.0.1:1220`, sem rede externa,
sem telemetria, Python só com a biblioteca padrão (zero dependências).
Toda simulação usa **semente fixa** — o mesmo resultado, sempre,
reproduzível e conferível.

## O que ele faz

- **Simulador de moeda e dado** com gerador pseudoaleatório próprio
  (LCG com semente 122): marcos de convergência em 10, 50, 100, …,
  100 mil lançamentos, frequência, desvio e leitura comentada.
- **Probabilidade exata de somas de dados** (fração simplificada:
  soma 7 com dois dados = 6/36 = 1/6), com a distribuição completa.
- **Combinação e binomial**: de "pelo menos um 6 em 4 jogadas" (51,77%,
  o problema de Pascal e Fermat) ao tamanho real da sena (1 em 50.063.860).
- **Tradutor de risco**: qualquer probabilidade vira porcentagem e
  "1 em N", com exemplos reais — moeda, dado, previsão de chuva, loteria.
- **Armadilha nomeada**: a falácia do jogador, explicada sem sermão.

## Demonstração (saída real, determinística)

```text
ARA 122 · Probabilidade Intuitiva — demo de 2026-12-16 (semente 122)

Moeda jogada 10000 vezes: 5045 caras (50,45%), 4955 coroas. Teórico: 50%.
Convergência da frequência de caras:
  n=    10  50,00%  ████████████████████
  n=    50  54,00%  ██████████████████████
  n=   100  53,00%  █████████████████████
  n=   500  52,40%  █████████████████████
  n=  1000  52,50%  █████████████████████
  n=  5000  51,18%  ████████████████████
  n= 10000  50,45%  ████████████████████

Dado de 6 lados jogado 6000 vezes (esperado ~1000 por face):
  face 1:  1045  (17,42%)  █████████████████████
  face 2:  1000  (16,67%)  ████████████████████
  face 3:  1024  (17,07%)  ████████████████████
  face 4:   963  (16,05%)  ███████████████████
  face 5:   980  (16,33%)  ████████████████████
  face 6:   988  (16,47%)  ████████████████████

Soma 7 com dois dados: 6 de 36 maneiras = 1/6 = 16,67%.

Risco traduzido (exemplos reais):
  Cara numa moeda honesta: 50% (1 em 2) — o 50% mais honesto que existe
  Sair 6 num dado: 16,67% (1 em 6) — em 6 jogadas, chance de NÃO sair nenhum 6 é 33%
  Soma 7 com dois dados: 16,67% (1 em 6) — a soma mais provável do jogo de tabuleiro
  Pelo menos um 6 em 4 jogadas de dado: 51,77% (1 em 1,9) — o problema que fez Pascal e Fermat inventarem a probabilidade
  Chuva num dia com previsão de 30%: 30% (1 em 3,3) — 30% não é "provavelmente não": em 10 dias assim, chove em ~3
  Acertar a sena (6 de 60): 0,000002% (1 em 50.063.860) — jogar toda semana por 80 anos ainda deixa a chance abaixo de 0,01%

⚠ Falácia do jogador: depois de 5 caras seguidas, a próxima jogada continua 50/50. A moeda não tem memória nem dívida — quem tem memória é a frequência acumulada, e ela converge sem "compensar".
```

## Painel web

![Print do painel do ARA 122](assets/print.png)

Preto profundo, vidro, neon roxo, dado gigante como herói e a chance em
número enorme. Arraste o slider de lançamentos (10 a 100 mil), alterne
moeda/dado e veja a curva de convergência se desenhar — o mesmo gerador
do núcleo, rodando em JS local. Suba com `./bin/ara122 serve` e abra
http://127.0.0.1:1220/.

## Gráfico gerado pelo próprio código

![Curva de convergência da frequência de caras](assets/grafico.svg)

`assets/grafico.svg` é gerado pelo comando `grafico`, byte a byte
determinístico (o `make check` confere com `diff`).

## Como rodar

Requer Python 3.10+. Sem instalar nada:

```bash
./bin/ara122 demo                          # demonstração offline determinística
./bin/ara122 demo --json                   # a mesma demo em JSON
./bin/ara122 simular exemplo/cenario.json  # cenário JSON (moeda/dado/soma/risco)
./bin/ara122 moeda 100000                  # 100 mil jogadas de moeda
./bin/ara122 dado 6000                     # 6 mil jogadas de dado
./bin/ara122 soma 7                        # probabilidade exata da soma 7
./bin/ara122 risco 0.001                   # traduz 0,1% para "1 em 1.000"
./bin/ara122 grafico > assets/grafico.svg  # regenera o gráfico
./bin/ara122 serve                         # simulador em 127.0.0.1:1220
./bin/ara122 --version
make test                                  # suíte de testes
make check                                 # testes + gráfico + demo + exemplo
```

## API JSON (só local)

| Rota | Método | O que devolve |
| --- | --- | --- |
| `/api/health` | GET | `{"ok":true,"agente":"ara122","porta":1220,...}` |
| `/api/demo` | GET | demo completa (moeda, dado, soma, exemplos) |
| `/api/simular` | POST | `{"experimento":"moeda","lancamentos":10000}` (ou `dado`, `soma`, `risco`) |

## Testes

```bash
python3 -m unittest discover -s tests -v
```

Cobrem o gerador determinístico, a convergência, a teoria (somas,
combinação, binomial, tradução de risco), demo/gráfico determinísticos,
o servidor (health/demo/POST/página) e a CLI de ponta a ponta.

## Privacidade

Nada sai desta máquina: o servidor escuta só em `127.0.0.1`, não há CDN,
fonte externa, analytics nem chamada de rede.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
