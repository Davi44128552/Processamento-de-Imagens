# Processamento-de-Imagens
Repositório dedicado a desenvolver códigos relacionado à disciplina de Processamento de Imagens (CK0167) da Universidade Federal do Ceará

# Trabalho 1
O trabalho 1 consiste em operações aplicadas na imagem de entrada. Na aplicação as seções são divididas da seguinte maneira:
 - Transformação de Intensidade
 - Histograma
 - Filtragem Espacial
 - Operações geométricas
 - Operações de domínio de frequência
 - Operações com cores

## Organização da aplicação
O código está organizado em duas pastas principais:
 - **algorithms**, contendo a lógica do programa, ou seja, onde os algoritmos de processamento de imagens estão sendo aplicados (O coração do trabalho);
 - **gui**, contendo os arquivos da interface gráfica, junto com a main, a qual roda a aplicação.

## Como executar a aplicação?
Para executar a aplicação, deve-se seguir os seguintes passos:
1. Criar o ambiente env python e ativá-lo por meio dos comandos:
```python3 -m venv .venv```
```source .venv/bin/activate```

2. Instalar as dependências, através do comando abaixo:
```pip install -r requirements.txt```

3. Executar a aplicação, pelo comando abaixo:
```python3 gui/main.py```

# Trabalho 2
O trabalho 2 consiste em um compressor/compactador de imagem que pega imagens (a de referência sendo bitmap) e comprime de forma a se ter um arquivo do menor tamanho possível, podendo também descompactar e trazer a imagem "original".

## Organização do trabalho
O código atual com o conteúdo do trabalho atual está organizado da seguinte forma:
 - **algorithms/Trabalho2**, contendo a lógica do compactador, os algoritmos aprendidos em aula e funções auxiliares que trabalham no processo de compactação e descompactação;
 - **gui**, contendo todo o código da interface gráfica, adicionando as novas funcionalidades (no caso, a compactação e descompactação de imagens);
 - **slides**, contendo o código TEX do conteúdo dos slides usados na apresentação.

## Como executar a aplicação?
O processo de execução desse trabalho é o mesmo do trabalho 1.