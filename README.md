<div align="center">

# 🏆 Bot Copa do Mundo 2026

### Notificador automático de resultados da Copa do Mundo via WhatsApp

[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)
[![WhatsApp](https://img.shields.io/badge/WhatsApp-25D366?style=for-the-badge&logo=whatsapp&logoColor=white)](https://web.whatsapp.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

**Receba no WhatsApp os resultados das suas seleções favoritas assim que o jogo terminar! ⚽📲**

</div>

---

## 📖 Sobre o projeto

Bot inteligente que monitora a **Copa do Mundo FIFA 2026** e envia automaticamente:

- 📸 **Print do card de resultado** (capturado direto do Google)
- 💬 **Mensagem formatada** com placar, local, cartões e mais
- 🏆 **Notificação INSTANTÂNEA** no WhatsApp assim que o jogo encerra

O bot detecta jogos ao vivo, ajusta dinamicamente o intervalo de verificação e nunca envia notificações duplicadas.

---

## ✨ Funcionalidades

- ✅ **Detecção automática** de jogos via API da ESPN
- ✅ **Captura de screenshot** do card de resultado no Google
- ✅ **Envio via WhatsApp Web** com Playwright (sessão persistente)
- ✅ **Intervalo dinâmico** de verificação:
  - 🔴 Jogo ao vivo → 1 min
  - ⏰ Jogo próximo → 5 min
  - 💤 Sem jogo → 30 min
- ✅ **Persistência de estado** (não envia notificações duplicadas)
- ✅ **Dashboard no console** com agenda completa
- ✅ **30+ seleções pré-cadastradas** com bandeiras e nomes em PT/EN
- ✅ **Suporte para grupos e fase mata-mata** da Copa 2026
- ✅ **Modo de teste interativo** com menu

---

## 🖼️ Demonstração

### Mensagem enviada no WhatsApp:

```
🏆 Resultado da Copa do Mundo 2026
Fase de Grupos
──────────────────────────────
⚽ 🇧🇷 Brasil  2 x 1  Marrocos 🇲🇦
──────────────────────────────
🏅 Vencedor: 🇧🇷 Brasil
⏱️ Encerrado
📍 Local: MetLife Stadium, East Rutherford
🟨 Amarelos: 3
🟥 Vermelhos: 0
──────────────────────────────
🤖 Mensagem automática
```

### Dashboard no console:

```
═══════════════════════════════════════════════════════════════════════
  📋 AGENDA DE JOGOS
═══════════════════════════════════════════════════════════════════════

📅 HOJE - 11/06/2026
──────────────────────────────────────────────────────────────────────
  ⭐ ⏰ 🇧🇷 Brasil           x Marrocos          🇲🇦
       Em 45 min (15:15)
       📍 MetLife Stadium, East Rutherford

     🔴 🇲🇽 México           x Estados Unidos    🇺🇸
       1 x 0 (AO VIVO)
       📍 Estádio Azteca, Mexico City
```

---

## 🚀 Instalação

### Pré-requisitos

- 🐍 **Python 3.10 ou superior** ([baixar aqui](https://www.python.org/))
- 📱 **WhatsApp** instalado no celular (para escanear QR Code)

### Passo a passo

#### 1️⃣ Clone o repositório

```bash
git clone https://github.com/SEU-USUARIO/copa-bot-2026.git
cd copa-bot-2026
```

#### 2️⃣ Instale as dependências

```bash
pip install playwright requests
```

#### 3️⃣ Instale o Chromium do Playwright

```bash
playwright install chromium
```

#### 4️⃣ Configure o contato

Abra o arquivo `copa_bot.py` e edite a linha:

```python
OUT = "Seu Nome no WhatsApp"  # Nome EXATO do contato/grupo
```

> 💡 **Dica:** Crie um grupo só com você no WhatsApp (ex: "Bot Copa") para testar sem incomodar ninguém.

#### 5️⃣ Ative as seleções que quer monitorar

No mesmo arquivo, mude `enabled` para `True` nas seleções desejadas:

```python
TEAMS = {
    "brasil":    {"enabled": True,  ...},  # ✅ Vai monitorar
    "argentina": {"enabled": True,  ...},  # ✅ Vai monitorar
    "uruguai":   {"enabled": False, ...},  # ❌ Não vai monitorar
    ...
}
```

---

## 🎮 Como usar

### Modo principal (monitora a Copa)

```bash
python copa_bot.py
```

> Na **primeira execução**, vai abrir o navegador para você escanear o **QR Code** do WhatsApp.  
> Depois disso, a sessão fica salva e não pede mais.

### Modo de teste (menu interativo)

```bash
python copa_bot.py teste
```

Menu de testes disponível:

| Opção | Descrição |
|-------|-----------|
| `[1]` | Envia mensagem simples (sem imagem) |
| `[2]` | Mostra dashboard de jogos |
| `[3]` | Print Brasil x Marrocos + Envio |
| `[4]` | Mostra grupos da Copa 2026 |
| `[5]` | Limpar histórico de notificações |

### Ver agenda do dia

```bash
python copa_bot.py jogos
```

---

## 📁 Estrutura do projeto

```
copa-bot-2026/
│
├── 📄 copa_bot.py              # Arquivo principal (tudo aqui)
├── 📄 README.md                # Este arquivo
├── 📄 LICENSE                  # Licença MIT
│
├── 📂 screenshots/             # Prints capturados (criada automaticamente)
│   └── Brasil_x_Marrocos_*.png
│
└── 📂 data/                    # Dados persistentes (criada automaticamente)
    └── notified.json           # Histórico de notificações enviadas
```

---

## ⚙️ Configurações avançadas

Todas as configurações estão no topo do `copa_bot.py`:

```python
# Intervalos de checagem (em segundos)
INTERVAL_LIVE_MATCH = 60          # 1 min quando tem jogo rolando
INTERVAL_NEAR_MATCH = 300         # 5 min quando jogo tá perto
INTERVAL_NO_MATCH_TODAY = 1800    # 30 min quando não tem jogo
INTERVAL_AFTER_END = 600          # 10 min após jogos do dia

# Tempo médio de duração (com prorrogação)
MATCH_DURATION_MINUTES = 120
```

### Adicionar uma nova seleção

Edite o dicionário `TEAMS` no `copa_bot.py`:

```python
TEAMS = {
    ...
    "minha_selecao": {
        "enabled": True,
        "name_pt": "Minha Seleção",
        "name_en": "My Team",      # Nome em inglês (ESPN usa)
        "flag": "🏳️",               # Emoji da bandeira
        "contact": OUT,
    },
}
```

---

## 🧠 Como funciona

```mermaid
graph TD
    A[Bot inicia] --> B[Login WhatsApp]
    B --> C[Busca jogos na ESPN]
    C --> D[Mostra agenda]
    D --> E{Tem jogo encerrado?}
    E -->|Sim| F[Tira print no Google]
    F --> G[Envia no WhatsApp]
    G --> H[Salva no histórico]
    E -->|Não| I[Calcula próximo intervalo]
    H --> I
    I --> J{Tem jogo ao vivo?}
    J -->|Sim| K[Espera 1 min]
    J -->|Não| L[Espera 5-30 min]
    K --> C
    L --> C
```

---

## 🛠️ Tecnologias utilizadas

| Tecnologia | Uso |
|------------|-----|
| 🐍 **Python 3.10+** | Linguagem principal |
| 🎭 **Playwright** | Automação do navegador |
| 🌐 **ESPN API** | Fonte de dados dos jogos |
| 🔍 **Google Search** | Captura do card de resultado |
| 📱 **WhatsApp Web** | Envio de mensagens |

---

## 🐛 Solução de problemas

<details>
<summary><b>❓ Erro: "Barra de pesquisa não encontrada"</b></summary>

O WhatsApp Web pode ter atualizado os seletores. Tente:
1. Limpar a sessão: delete a pasta `~/.perfil_copa_bot`
2. Rodar de novo e escanear QR Code
3. Aguardar uns 10 segundos antes do bot tentar buscar

</details>

<details>
<summary><b>❓ Erro: "ChromeDriver only supports version X"</b></summary>

Esse erro é do Selenium (versão antiga). Esse bot usa **Playwright**, que não tem esse problema.  
Certifique-se de ter rodado: `playwright install chromium`

</details>

<details>
<summary><b>❓ O bot não acha o card no Google</b></summary>

O Google muda os seletores do card de esporte. Para descobrir o novo seletor:
1. Abra o Chrome em https://www.google.com/search?q=Brasil+x+Marrocos
2. Aperte F12 → Console
3. Cole este código:
```javascript
document.querySelectorAll('#sports-app, .g-blk, [data-attrid*="sports"]').forEach(el => {
    const r = el.getBoundingClientRect();
    el.style.border = "3px solid red";
    console.log(`${el.tagName}: ${Math.round(r.width)}x${Math.round(r.height)}`);
});
```
4. Veja qual elemento foi pintado de vermelho e adicione o seletor no código.

</details>

<details>
<summary><b>❓ Recebo notificações duplicadas</b></summary>

Verifique o arquivo `data/notified.json` — ele guarda os jogos já notificados.  
Se quiser limpar: rode `python copa_bot.py teste` e escolha a opção **[5]**.

</details>

---

## 🤝 Contribuindo

Contribuições são muito bem-vindas! 

1. Faça um fork do projeto
2. Crie uma branch: `git checkout -b feature/MinhaFeature`
3. Commit suas mudanças: `git commit -m 'Adiciona MinhaFeature'`
4. Push para a branch: `git push origin feature/MinhaFeature`
5. Abra um Pull Request

---

## 📝 Roadmap

- [x] Notificação ao final do jogo
- [x] Captura de print do Google
- [x] Sessão persistente do WhatsApp
- [x] Intervalo dinâmico de checagem
- [x] Dashboard no console
- [x] Persistência de notificações
- [ ] Notificação **antes** do jogo começar (30 min antes)
- [ ] Suporte a múltiplos contatos diferentes por seleção
- [ ] Interface web pra configurar
- [ ] Estatísticas pós-Copa (quantas vitórias, gols, etc)
- [ ] Suporte a outras competições (Champions, Libertadores)

---

<div align="center">

**Vamos torcer juntos pela Copa de 2026! 🏆⚽🇧🇷**

Made with ❤️ and ☕ in Brasil

</div>
