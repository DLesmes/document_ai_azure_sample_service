.PHONY: help install clean

help:
	@echo "Available commands:"
	@echo "  make install    Install dependencies with uv"
	@echo "  make clean      Remove cache files and output directory"

install:
	uv venv
	uv pip install -r requirements.txt

clean:
	rm -rf output/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
