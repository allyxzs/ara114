.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara114 demo

grafico:
	./bin/ara114 grafico assets/grafico.svg

serve:
	./bin/ara114 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara114 grafico /tmp/grafico-114.svg
	diff assets/grafico.svg /tmp/grafico-114.svg
	./bin/ara114 demo > /dev/null
	./bin/ara114 consultar exemplo/consulta-exemplo.json > /dev/null

clean:
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
