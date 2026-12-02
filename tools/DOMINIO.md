# Chegada do domínio foyer.digital — roteiro do dia 03/08/2026

Checklist na ordem exata. Nada aqui é destrutivo até o passo 4; dá para voltar
atrás a qualquer momento removendo o arquivo CNAME.

## 00. A ZONA COMPLETA — para recriar na GoDaddy

Tudo o que existe no DNS de `foyer.digital` em 02/08/2026, 21h30 de Brasília,
já com a virada do site feita. Ao mudar os nameservers da Wix para a GoDaddy,
TODAS estas linhas precisam existir do outro lado ANTES da troca. O que não
estiver lá some no instante em que a GoDaddy assume — inclusive o e-mail.

| Tipo | Nome | Valor | Prioridade |
|---|---|---|---|
| A | `@` | `185.199.108.153` | — |
| A | `@` | `185.199.109.153` | — |
| A | `@` | `185.199.110.153` | — |
| A | `@` | `185.199.111.153` | — |
| CNAME | `www` | `pedrocobron-ops.github.io` | — |
| MX | `@` | `aspmx.l.google.com` | 10 |
| MX | `@` | `alt1.aspmx.l.google.com` | 20 |
| MX | `@` | `alt2.aspmx.l.google.com` | 30 |
| MX | `@` | `alt3.aspmx.l.google.com` | 40 |
| MX | `@` | `alt4.aspmx.l.google.com` | 50 |
| TXT | `@` | `v=spf1 include:_spf.google.com ~all` | — |
| TXT | `@` | `google-site-verification=JIdgUmQ6Rhk8ZCyaMWJNAX9JUiDGQ6whWs5KxJahbM8` | — |
| TXT | `@` | `google-site-verification=D_UqCmCcYkqqKg8YGniJZfd_UAqmfHZolfj5TUKSneE` | — |

**Os dois TXT do `google-site-verification` não são decoração.** São eles que
sustentam a verificação do domínio no Search Console — que, por sua vez,
sustenta a publicação no Publisher Center. Perder os dois é perder as duas
coisas de uma vez.

**Fica de fora, de propósito:** o `CNAME pt → cdn1.wixdns.net`. É sobra do
recurso de tradução da Wix, nenhuma página do site aponta para ele
(conferido), e recriá-lo amarraria o domínio à Wix justamente na hora de
soltá-lo.

**Não existe hoje, e não precisa criar:** CAA e DMARC.

TTL dos nameservers: 6 horas. É o tempo máximo para a troca valer no mundo
inteiro — quem já consultou o domínio nas últimas 6h continua indo à Wix até
o prazo vencer.

### Por que a ordem importa, e por que não foi feito em 02/08

A GoDaddy não deixa cadastrar registro nenhum enquanto o DNS estiver na Wix.
A tela diz, com todas as letras: *"Para atualizar os registros DNS, altere
seus servidores de nomes para os servidores de nomes padrão da GoDaddy"*.
Ou seja, a zona só abre para edição DEPOIS da troca — e nasce vazia.

Entre a troca e a última linha cadastrada, o `foyer.digital` fica sem
servidor de e-mail. Quem escrever para `pedroamaral@foyer.digital` nesse
intervalo pode receber a mensagem de volta. Digitando com cuidado, são 15 a
20 minutos.

Por isso a mudança foi adiada de 02/08 (véspera do lançamento) para 04/08:
o DNS na Wix não custa nada e não atrapalha nada. O único motivo para mudar
é poder cancelar o plano da Wix, e isso espera.

### A ordem de execução, no dia

1. **GoDaddy → Domínio → DNS → Servidores de nomes → usar os padrão da
   GoDaddy.** É a partir daqui que o relógio corre.
2. **Primeiro o e-mail:** os 5 `MX` da Google e o `TXT` do SPF. Nada mais
   antes disso. Com essas seis linhas no ar, o pior já passou.
3. **Depois o site:** os 4 `A` do GitHub Pages e o `CNAME` do `www`.
4. **Por último o Google:** os 2 `TXT` de `google-site-verification`.
5. **Não recriar** o `CNAME pt`.
6. Conferir tudo no ar (`dig` ou dns.google) antes de dar por encerrado.
7. **Só então** cancelar o plano da Wix.

## 00-B. AS FOTOS NO CLOUDFLARE R2 (20/10/2026)

O GitHub Pages aceita 1 GB por site; as fotos passavam de 800 MB. Agora:

- Conta Cloudflare: Pedrocobron@gmail (plano Free). Domínio foyer.digital
  adicionado na Cloudflare com a zona importada (seção 00), tudo "DNS only".
- Nameservers atribuídos pela Cloudflare: frida.ns.cloudflare.com e
  neil.ns.cloudflare.com. Trocar na GoDaddy (hoje ns4/ns5.wixdns.net).
- R2: bucket `foyer-fotos` (Standard, ENAM). Endereço público de teste:
  https://pub-36dc382dfe4449bf89a3a04befb10c6c.r2.dev. Endereço definitivo
  (custom domain do bucket, só depois da troca de nameservers):
  https://img.foyer.digital. Depois de ligado, desligar o r2.dev.
- Chave de API `github-foyer` (Object Read & Write, só foyer-fotos, Forever).
  Os valores moram nos segredos do repositório: R2_ACCOUNT_ID,
  R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY. Nunca passam por chat.
- Quem sobe: tools/fotos_r2.py (pages.yml, agendadas.yml, youtube.yml), depois
  do build e antes do Pages. Sobe assets/uploads, acervo, thumbs e social.
- Quem aponta: build_pages.py lê FOYER_CDN (env dos três fluxos) e troca as
  referências no fim da montagem; so-o-site.sh tira as quatro pastas do site
  publicado. A Coxia recebe o mesmo endereço por __FOYER_CDN__.
- Para mudar de r2.dev para img.foyer.digital: trocar FOYER_CDN nos três
  fluxos. O repositório segue com as fotos (cópia de segurança).

## 0. O RETRATO DE ANTES — para desfazer, se precisar

Estado do domínio em 02/08/2026, 12h20 de Brasília, antes de mexer em nada.
Registrador: GoDaddy (vence 24/06/2027). DNS: nameservers da Wix
(`ns4.wixdns.net`, `ns5.wixdns.net`), então quem manda nos registros é o
painel da Wix. TTL de 1 hora — mudanças levam até uma hora para valer para
todo mundo.

| O quê | Valor de antes |
|---|---|
| `A` de `foyer.digital` | `185.230.63.186`, `185.230.63.171`, `185.230.63.107` (Wix) |
| `CNAME` de `www` | `cdn1.wixdns.net` |
| `MX` | `aspmx.l.google.com` (10), `alt1` (20), `alt2` (30), `alt3` (40), `alt4` (50) |
| `TXT` | `v=spf1 include:_spf.google.com ~all` |
| `TXT` | `google-site-verification=JIdgUmQ6Rhk8ZCyaMWJNAX9JUiDGQ6whWs5KxJahbM8` |
| `TXT` | `google-site-verification=D_UqCmCcYkqqKg8YGniJZfd_UAqmfHZolfj5TUKSneE` |
| `CAA` | nenhum |
| `_dmarc` | nenhum |

**Para voltar atrás:** devolver os três `A` e o `CNAME` de `www` acima, e
apagar o arquivo `CNAME` da raiz do repositório. O site antigo volta em até
uma hora.

**Nunca mexer no `MX` nem nos `TXT`:** são o e-mail da empresa
(`pedroamaral@foyer.digital`) e a verificação do Google. Trocar o site não
tem nada a ver com o e-mail — o e-mail continua na Google, onde sempre esteve.

## 1. DNS (no painel onde o domínio está registrado)

- Registro `A` de `foyer.digital` para os IPs do GitHub Pages:
  `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
- Registro `CNAME` de `www.foyer.digital` → `pedrocobron-ops.github.io`
- TTL baixo (300s) facilita ajustes no dia.

## 2. GitHub Pages

- Repositório → Settings → Pages → Custom domain: `foyer.digital`
  (isso cria o arquivo `CNAME` na publicação; como o deploy é por Actions,
  TAMBÉM criar o arquivo `CNAME` na raiz do repositório com o conteúdo
  `foyer.digital` para ele ir junto em cada deploy).
- Aguardar o certificado e marcar **Enforce HTTPS**.
- O GitHub redireciona sozinho os endereços antigos
  `pedrocobron-ops.github.io/FOYER.DIGITAL---SITE/...` para o domínio novo
  (importante: preserva os links já indexados).

## 3. O site

- Em `tools/build_pages.py`, trocar a linha do `BASE` para
  `https://foyer.digital` (ou exportar `FOYER_BASE=https://foyer.digital`
  no workflow) e fazer push: canonical, og:url, sitemaps, feed e JSON-LD
  passam todos para o domínio novo num build só.
- Conferir no ar: `curl -s https://foyer.digital/robots.txt` deve listar os
  sitemaps já com o domínio novo.

## 4. Google Search Console

**Onde está (02/12/2026):** a propriedade de Domínio foyer.digital mora na
conta Google pessoal do Pedro que termina em "cobron1" (não na conta do
programa, que não tem acesso). Verificada pelo TXT da seção 00. O Search
Console avisa de um token de verificação não usado: é o segundo TXT, e pode
ficar.

- Criar propriedade **Domínio** (`foyer.digital`) com verificação por DNS TXT.
- Enviar `sitemap.xml` e `sitemap-news.xml`.
- Em seguida (não precisa esperar indexar): Publisher Center.

## 5. Google Publisher Center (Google Notícias)

- publishercenter.google.com → adicionar publicação "FOYER",
  território Brasil, idioma português.
- Fonte: o domínio verificado no Search Console (mesma conta Google).
- Logo quadrada e retangular: `assets/logo/pwa-512.png` e
  `assets/logo/src/foyer-banner.png`.
- Seções sugeridas: Notícias (feed.xml), Em Cartaz (cat-em-cartaz.html),
  Guias (cat-guia.html), Bastidores (cat-bastidores.html).

## 6. AdSense + LGPD (depois do Publisher Center)

- Pedir revisão do site no AdSense com o domínio novo.
- Ativar o banner de consentimento LGPD/cookies antes de rodar anúncios
  (pendência conhecida; implementar quando o AdSense aprovar).

## 7. Supabase e app (nada quebra, mas conferir)

- Métricas/newsletter: continuam funcionando (chamadas saem do navegador
  para o Supabase, independem do domínio).
- Aplicativo instalado: quem instalou pelo endereço antigo continua
  funcionando via redirecionamento; novas instalações já nascem no domínio.
- Notificações: sem mudança (as inscrições são por navegador, não por URL).

## 8. Wix

- Só cancelar o Wix DEPOIS de confirmar o domínio apontado e o site no ar
  (as imagens já são 100% locais desde 23/07; nenhuma dependência restante).
