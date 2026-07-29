# Automação de Atendimento por E-mail

Este projeto automatiza o processamento de e-mails de documentação recebidos por um cliente, valida os anexos, envia respostas por e-mail e organiza os arquivos no Google Drive.

## O que o projeto faz

- Conecta-se à caixa de entrada do Gmail
- Identifica e-mails com assunto de atendimento
- Baixa anexos em PDF
- Valida se a documentação está completa
- Envia e-mails de confirmação ou pendência
- Faz upload dos arquivos para pastas específicas no Google Drive

## Estrutura do projeto

- app/monitor_atendimento/: módulo principal da automação
  - bot.py: ponto de entrada do robô
  - email_monitor.py: lógica de leitura, validação e processamento de e-mails
  - drive.py: integração com o Google Drive
  - envio_email.py: envio de e-mails por SMTP

## Requisitos

- Python 3.10+
- Conta do Gmail com app password configurada
- Credencial do Google Drive em formato JSON (`client_secret.json`)

## Como instalar

1. Acesse a pasta do projeto:
   ```bash
   cd C:\Automacao_PF\aula_12_hyperautomation
   ```

2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Configuração

Crie um arquivo `.env` dentro da pasta `app` com as variáveis abaixo:

```env
EMAIL=seu_email@gmail.com
SENHA_APP=sua_app_password
```

Também coloque o arquivo `client_secret.json` na pasta `app` para autenticação do Google Drive.

## Como executar

A partir da pasta `app`:

```bash
python monitor_atendimento/bot.py
```

Ou, se preferir, pela compatibilidade antiga:

```bash
python teste_email/bot.py
```

## Observações

- O projeto usa autenticação OAuth para o Google Drive.
- O primeiro acesso pode abrir uma janela de autenticação no navegador.
- Os arquivos baixados ficam na pasta `app/downloads`.

## Próximos passos

- Adicionar agendamento automático
- Criar logs mais detalhados
- Melhorar tratamento de erros e exceções
