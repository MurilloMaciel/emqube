# emqubestudio.com

Site institucional da EmQube (EMQUBE TECNOLOGIA E SERVICOS LTDA), publicado no GitHub Pages a partir da pasta `docs/` (Settings → Pages → branch `main`, pasta `/docs`), com o domínio `emqubestudio.com` (arquivo `docs/CNAME`). `brand/` e este README ficam fora do site.

HTML e CSS estáticos, sem build e sem requisições externas.

## DNS (Namecheap → Advanced DNS)

- 4 registros **A** em `@`: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153
- **CNAME** `www` → `murillomaciel.github.io.`
- Remover o redirecionamento padrão do Namecheap (URL Redirect Record / Redirect Domain).
- Manter **Mail Settings = Email Forwarding** (redireciona `contact@emqubestudio.com`).
- TXT de verificação do Google Search Console em `@` (propriedade de Domínio), necessário para o Play Console verificar o site da organização.

## Logo e identidade

- Símbolo: cubo isométrico com dois Ms encaixados (M³, de Murillo Minuscoli Maciel), com versão lisa (favicon e tamanhos pequenos) e versão com grade de pixels (tamanhos grandes).
- Lettering: **Russo One** (SIL Open Font License 1.1, uso comercial livre), convertida em contornos no SVG; o "Q" é o "O" da fonte com a barra de acento. Licença em `brand/fonts/OFL-RussoOne.txt`.
- Arquivos em `docs/assets/logo/`: `emqube-logo*.svg` (símbolo + nome), `emqube-mark*.svg` (só o símbolo), `-grid` (com grade), `-dark` (para fundo escuro). `docs/favicon.svg`.
- Gerados por `python3 brand/build_logo.py` (requer `pip install fonttools brotli`). **Cores provisórias** (marinho + âmbar): para trocar a paleta, edite `PALETTES` no script e rode de novo.
