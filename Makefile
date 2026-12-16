.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara122 demo

grafico:
	./bin/ara122 grafico assets/grafico.svg

serve:
	./bin/ara122 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara122 grafico /tmp/grafico-122.svg
	diff assets/grafico.svg /tmp/grafico-122.svg
	./bin/ara122 demo > /dev/null
	./bin/ara122 simular exemplo/cenario.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
