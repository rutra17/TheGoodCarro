🏎️ The Good 1B - Max Verstappen 4WD Robot

Projeto de Robótica Computacional simulando um robô móvel autônomo com supervisão via Node-RED e física realista.

📋 Sobre o Projeto

Este projeto consiste na simulação de um robô móvel 4WD ("Max Verstappen") em um ambiente confinado e não-linear (Pista Sinuosa). O sistema utiliza uma arquitetura de comunicação bidirecional HTTP para telemetria em tempo real e controle remoto.

Principais Funcionalidades

Física Realista: Simulação de inércia, atrito e colisão utilizando PyBullet.

Ambiente Procedural: Pista gerada matematicamente com curvas senoidais e 6 obstáculos dinâmicos.

Comunicação Bidirecional: - O Robô envia dados de sensores e velocidade.

O Dashboard envia comandos de Start/Stop (Controle Reverso).

Dashboard Supervisório: Visualização de gráficos, velocímetros e alertas em tempo real.

🚀 Como Rodar o Projeto

Pré-requisitos

Python 3.x instalado.

Node.js e Node-RED instalados.

Passo 1: Instalação das Dependências Python

No terminal, dentro da pasta raiz do projeto:

pip install -r requirements.txt


Passo 2: Configuração do Node-RED

Inicie o Node-RED no terminal:

node-red


Instale o pacote de dashboard (caso não tenha):

npm install node-red-dashboard


Acesse http://localhost:1880.

Vá em Menu > Import e selecione o arquivo dashboard/flow.json deste repositório.

Clique em Deploy.

Abra o Dashboard em http://localhost:1880/ui.

Passo 3: Executar a Simulação

Em outro terminal, execute o script do robô:

cd src
python carro.py


🎮 Controles

Ao iniciar o script Python, o robô aparecerá na simulação parado (Freio de mão ativo).

Vá ao Dashboard no navegador.

Ative o switch "MOTOR GERAL" para iniciar a missão.

O robô navegará autonomamente desviando dos 6 obstáculos até a linha de chegada.

🛠️ Tecnologias Utilizadas

Linguagem: Python

Simulador: PyBullet

Middleware: HTTP (Requests Library)

Supervisório: Node-RED + Dashboard UI

Análise de Dados: Pandas & Matplotlib (Geração de logs CSV e gráficos pós-missão)

👥 Autores

[Artur Tabosa]

[Bruno Xavier]

[Henrique Chen]

[Gabriel Loyo]

[Yago Barbosa]