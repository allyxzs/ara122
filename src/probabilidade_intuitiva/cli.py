"""CLI do ARA 122 Probabilidade Intuitiva.

  bin/ara122 demo [--json]
  bin/ara122 simular exemplo/cenario.json [--json]
  bin/ara122 moeda [lancamentos] · dado [lancamentos] · soma [7]
  bin/ara122 risco 0.001
  bin/ara122 grafico [arquivo.svg]
  bin/ara122 serve [--porta 1220]
"""
import json
import sys

from . import core
from .grafico import gerar_grafico
from .server import servir

AJUDA = f"""ARA 122 · Probabilidade Intuitiva {core.VERSAO}
A moeda não tem memória; a frequência é que converge.

Chance e risco com exemplos reais: moeda e dado simulados com semente
fixa (determinístico), probabilidade exata de somas, binomial e a
tradução de qualquer probabilidade para "1 em N". Tudo local e privado.

Uso:
  ./bin/ara122 demo                       demonstração offline determinística
  ./bin/ara122 demo --json                a mesma demo em JSON
  ./bin/ara122 simular exemplo/cenario.json
  ./bin/ara122 moeda 10000                joga a moeda 10 mil vezes (semente fixa)
  ./bin/ara122 dado 6000                  joga o dado 6 mil vezes
  ./bin/ara122 soma 7                     probabilidade exata da soma 7 (2 dados)
  ./bin/ara122 risco 0.001                traduz 0,1% para "1 em N"
  ./bin/ara122 grafico                    imprime assets/grafico.svg
  ./bin/ara122 grafico arq.svg            grava o gráfico em arq.svg
  ./bin/ara122 serve                      simulador em http://127.0.0.1:{core.PORTA_PADRAO}/
  ./bin/ara122 --version                  versão
  ./bin/ara122 help                       esta ajuda

O cenário de exemplo é JSON: {{"experimento": "moeda"|"dado"|"soma"|"risco", ...}}.
"""


def _inteiro(texto, padrao):
    if texto is None:
        return padrao
    try:
        return int(texto)
    except ValueError:
        raise core.ErroProbabilidade(f"esperava um inteiro, recebi {texto!r}")


def executar_cenario(cenario):
    if not isinstance(cenario, dict):
        raise core.ErroProbabilidade("cenário precisa ser um objeto JSON")
    experimento = cenario.get("experimento", "moeda")
    semente = cenario.get("semente", core.SEMENTE_PADRAO)
    if experimento == "moeda":
        return core.simular_moeda(cenario.get("lancamentos", 10000), semente)
    if experimento == "dado":
        return core.simular_dado(cenario.get("lancamentos", 6000),
                                 cenario.get("lados", 6), semente)
    if experimento == "soma":
        return core.probabilidade_soma_dados(cenario.get("soma", 7),
                                             cenario.get("dados", 2),
                                             cenario.get("lados", 6))
    if experimento == "risco":
        return core.traduzir_risco(cenario.get("probabilidade", 0.5))
    raise core.ErroProbabilidade("experimento precisa ser moeda, dado, soma ou risco")


def _imprimir_resultado(resultado):
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
    if "leitura" in resultado:
        print(resultado["leitura"])


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    comando = args[0] if args else "help"
    resto = args[1:]
    try:
        if comando in ("help", "--help", "-h"):
            print(AJUDA)
            return 0
        if comando in ("--version", "-v", "version"):
            print(f"ara122 {core.VERSAO}")
            return 0
        if comando == "demo":
            d = core.demo()
            if "--json" in resto:
                print(json.dumps({"ok": True, **d}, ensure_ascii=False, indent=2))
            else:
                sys.stdout.write(core.relatorio_demo(d))
            return 0
        if comando == "grafico":
            svg = gerar_grafico()
            destino = next((a for a in resto if not a.startswith("--")), None)
            if destino:
                with open(destino, "w", encoding="utf-8") as arq:
                    arq.write(svg)
            else:
                sys.stdout.write(svg)
            return 0
        if comando == "serve":
            porta = core.PORTA_PADRAO
            if "--porta" in resto:
                porta = _inteiro(resto[resto.index("--porta") + 1], porta)
                if not 1 <= porta <= 65535:
                    raise core.ErroProbabilidade(f"porta inválida: {porta}")
            servir(porta)
            return 0
        if comando == "simular":
            arquivo = next((a for a in resto if not a.startswith("--")), None)
            if not arquivo:
                raise core.ErroProbabilidade("uso: simular <cenario.json>")
            try:
                with open(arquivo, encoding="utf-8") as arq:
                    cenario = json.load(arq)
            except (OSError, ValueError):
                raise core.ErroProbabilidade(f"não consegui ler JSON de {arquivo}")
            resultado = executar_cenario(cenario)
            if "--json" in resto:
                print(json.dumps({"ok": True, "resultado": resultado},
                                 ensure_ascii=False, indent=2))
            else:
                rotulo = cenario.get("rotulo")
                if rotulo:
                    print(rotulo)
                _imprimir_resultado(resultado)
            return 0
        if comando == "moeda":
            _imprimir_resultado(core.simular_moeda(_inteiro(resto[0] if resto else None, 10000)))
            return 0
        if comando == "dado":
            _imprimir_resultado(core.simular_dado(_inteiro(resto[0] if resto else None, 6000)))
            return 0
        if comando == "soma":
            _imprimir_resultado(core.probabilidade_soma_dados(
                _inteiro(resto[0] if resto else None, 7)))
            return 0
        if comando == "risco":
            if not resto:
                raise core.ErroProbabilidade("uso: risco <probabilidade entre 0 e 1>")
            try:
                p = float(resto[0].replace(",", "."))
            except ValueError:
                raise core.ErroProbabilidade(f"probabilidade inválida: {resto[0]!r}")
            _imprimir_resultado(core.traduzir_risco(p))
            return 0
        print(f"comando desconhecido: {comando}\n", file=sys.stderr)
        print(AJUDA)
        return 1
    except core.ErroProbabilidade as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
