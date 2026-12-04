Aqui está o `README.md` atualizado com o nome e o link real do seu repositório (`Fuga-do-complexo` no perfil `grazynoronha08`):

```markdown
# Fuga do Complexo

Jogo 2D de furtividade (*stealth*) e quebra-cabeças desenvolvido em **Python** com **PyOpenGL** e **GLFW** para a disciplina de **Computação Gráfica** da **Universidade Federal do Ceará (UFC) — Campus de Russas**.

---

## Sobre o Jogo

O jogador assume o papel de um agente infiltrado em um complexo de segurança dividido em 4 setores principais. O objetivo é atravessar cada sala evitando guardas, lasers temporizados e sensores de vigilância, recuperar o artefato no núcleo e escapar pela saída verde antes que o protocolo de emergência zere o cronômetro.

### Mecânicas e Fases
* **Tela Inicial e Seleção de Personagem:** Escolha entre o agente **Homem** ou **Mulher** em interface *pixel art* personalizada.
* **Sala 1 — Área de Vigilância:** Desvie das rotas de patrulha dos guardas utilizando os abrigos sombrios (`H`) e encontre o cartão de acesso correto entre portas verdadeiras e portas falsas sorteadas a cada partida.
* **Sala 2 — Corredor de Lasers:** Calcule o tempo de ativação dos lasers sincronizados no piso e colete o próximo cartão.
* **Sala 3 — Setor Escuro:** Navegue por um labirinto com iluminação dinâmica via *fragment shader*, encontre a lanterna, gerencie a bateria e colete a **algema** única do complexo.
* **Sala 4 — Núcleo do Complexo:**
  * Desconecte os 3 terminais (**Fio Azul**, **Fio Vermelho** e **Fio Verde**) para liberar a barreira do cofre.
  * Utilize a algema coletada para neutralizar um guarda ao entrar em contato com ele.
  * Explore o setor escuro nordeste com visibilidade reduzida.
  * **Protocolo de Emergência:** Ao coletar o artefato, um cronômetro de **45 segundos** é ativado, acionando barreiras extras e colocando os guardas em perseguição até a extração.

---

## Controles

| Tecla | Ação |
| :--- | :--- |
| `W` `A` `S` `D` ou `Setas` | Movimentar o agente / Alternar personagem no menu |
| `Espaço` ou `Enter` | Iniciar jogo / Confirmar |
| `E` | Desconectar fios nos terminais (Sala 4) |
| `F` | Ligar ou desligar a lanterna (economiza bateria) |
| `R` | Reiniciar a partida |

---

## Estrutura do Projeto

```text
Fuga-do-complexo/
├── main.py              # Loop principal GLFW, câmera 2D, estados e lógica das salas
├── renderer.py          # Pipeline OpenGL 3.3 Core, shaders, projeção ortográfica e texturas
├── map_manager.py       # Matriz do mapa, colisão AABB, raycasting de visão e iluminação local
├── entities.py          # Classes Player, StealthGuard, TimedLaser, PulsingSensor, Collectible e EnigmaTerminal
├── ui.py                # Renderização procedural de fonte e banners em pixel art (Pillow + OpenGL)
├── requirements.txt     # Dependências Python do projeto
├── shaders/
│   ├── vertex.glsl      # Vertex shader 2D
│   └── fragment.glsl    # Fragment shader com iluminação radial e tint
└── textures/            # Sprites em pixel art (agentes, guardas, abrigo, algema, terminais, etc.)

```

---

## Como Executar

### 1. Pré-requisitos

* Python 3.10 ou superior instalado
* Placa de vídeo / driver com suporte a **OpenGL 3.3 Core Profile**

### 2. Instalação e Execução

```bash
# Clone o repositório
git clone [https://github.com/grazynoronha08/Fuga-do-complexo.git](https://github.com/grazynoronha08/Fuga-do-complexo.git)
cd Fuga-do-complexo

# (Opcional) Crie e ative um ambiente virtual
python -m venv venv
# No Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# No Linux/macOS:
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt

# Execute o jogo
python main.py

```

---

## Tecnologias Utilizadas

* **Python 3**
* **PyOpenGL** & **GLFW** (janela, contexto OpenGL 3.3 Core e entrada de teclado)
* **NumPy** (matrizes de transformação ortográfica, *view* e *model*)
* **Pillow (PIL)** (carregamento de sprites e geração dinâmica de texto/HUD em pixel art)
