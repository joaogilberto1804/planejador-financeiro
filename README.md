# MetaFlux — Planejador Financeiro (MVP)

Aplicação **Streamlit** para planejamento financeiro com metas do tipo **valor** (ex.: comprar casa) e **renda** (ex.: aposentadoria), projetando cenários **Conservador, Moderado e Otimista** com ajuste por **IPCA**.

## Rodar localmente (Windows/macOS/Linux)

1. Instale **Python 3.10+**.
2. (Opcional) Crie um ambiente virtual:
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```
3. Instale dependências:
   ```bash
   pip install -r requirements.txt
   ```
4. Rode o app localmente:
   ```bash
   streamlit run app.py
   ```
5. Abra o link que aparecer no terminal (ex.: http://localhost:8501).

## Publicar no Streamlit Cloud (via GitHub)

1. Crie uma conta no GitHub e um **repositório público** (ex.: `metaflux-mvp`).  
2. Envie estes arquivos para a raiz do repositório:
   - `app.py`
   - `requirements.txt`
   - `.streamlit/config.toml`
   - `assets/metaflux_logo.png` (opcional)
3. Acesse https://streamlit.io/cloud e **conecte seu GitHub**.
4. Clique em **New app** → escolha o repositório e branch (geralmente `main`) → **Main file path**: `app.py` → **Deploy**.
5. Se aparecer erro, clique em **Manage app** → **Logs** para ver detalhes.

### Erros comuns e soluções
- **ModuleNotFoundError**: falta dependência → confira `requirements.txt` e faça novo deploy.
- **App not found / File path**: `app.py` não está na raiz ou nome diferente → ajuste o caminho.
- **Timeout ao carregar**: verifique os **Logs**; ocasionalmente é instabilidade. Tente **Restart**.
- **Imagem do logo não aparece**: confirme o arquivo em `assets/metaflux_logo.png` no GitHub.

### Dicas
- Edite o tema em `.streamlit/config.toml`.
- Os valores mostrados nas metas são **reais** (IPCA aplicado), em R$ de hoje.
- Para metas de renda, a taxa de retirada padrão é **6%/ano**; ajuste na barra lateral.
