# 🥧 A Rota de Morgantha - Caixeiro Viajante & Vendas RPG

Este projeto é uma aplicação web interativa que resolve o clássico **Problema do Caixeiro Viajante (TSP)**, aplicado ao contexto do RPG *Dungeons & Dragons* (domínio de Strahd). A bruxa Morgantha precisa vender suas tortas amaldiçoadas em todas as cidades do reino, minimizando os dias de viagem, mas maximizando as vendas através de mecânicas de rolagem de dados.

A aplicação combina um backend em **Python (Flask)** para execução dos algoritmos de busca (Subida de Encosta e Têmpera Simulada) e simulação de vendas, com um frontend em **HTML/CSS/JavaScript** para exibição de matrizes, logs de iteração e geração de relatórios em PDF.

## 🛠️ Tecnologias Utilizadas

- **Backend:** Python 3.8+ (Flask)
- **Frontend:** HTML5, CSS3, JavaScript (Vanilla)
- **Geração de PDF:** ReportLab
- **Algoritmos:** Heurísticas de Busca Local (Hill Climbing e Simulated Annealing)

---

## ⚙️ Pré-requisitos, Instalação e Execução

Para rodar este projeto, você precisará do **Python** instalado em sua máquina e de algumas bibliotecas específicas.

### 1. Flask + reportlab
pip install Flask reportlab

### 2. Execução
python app.py

O terminal exibirá algo como: * Running on http://127.0.0.1:5000.

Abra o seu navegador de preferência e acesse!