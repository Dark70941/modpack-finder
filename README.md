# Modpack Finder

Site onde a pessoa descreve, em português, inglês ou espanhol e com as próprias palavras, o modpack de Minecraft que quer jogar — e também o que **não** quer nele. O site busca modpacks, mods e shaders reais na API pública do [Modrinth](https://modrinth.com), complementa com um catálogo manual dos modpacks/mods famosos do CurseForge (54 entradas) e com um índice semântico local, e devolve os que combinam com a vibe pedida, com imagem, descrição e link oficial de download.

Publicado em https://dark70941.github.io/modpack-finder/ (repo `Dark70941/modpack-finder`).

## O que funciona

- Prompt livre nos 3 idiomas, traduzido para termos/categorias de busca, com busca também pelas palavras originais (temas nomeados tipo "demon slayer", "pokemon", "super-herói" funcionam)
- **Interface inteira nos 3 idiomas** (PT/EN/ES): chips de exemplo, opções dos selects, botões, selos, favoritos/histórico, status/erros, rodapé e título da aba; trocar de idioma com resultados na tela retraduz tudo sem refazer a busca e sem perder filtros/favoritos (descrições de packs são conteúdo da fonte e ficam no idioma original)
- **Tolerância a erro de digitação** nos temas conhecidos ("pokemom", "terrrror", "maggia" são corrigidos), sem casamento por substring solta
- **Autocomplete** enquanto digita, só com sugestões que a busca sabe responder (temas + títulos do catálogo), nos 3 idiomas
- Campo "o que você NÃO quer" — filtra resultados indesejados (modpacks e mods sugeridos) e orienta como remover um mod com segurança (checando dependências)
- Filtros de versão do Minecraft, loader (Fabric/Forge/NeoForge/Quilt) e força do PC, valendo para **todas** as fontes (Modrinth, catálogo manual e índice semântico)
- **Ordenar por** relevância (padrão), mais downloads ou atualizado recentemente, sem refazer a busca
- Cards com ícone (ou avatar de letra), descrição, loader como primeira tag, categorias, downloads, versões, **estimativa de RAM** (faixa, ex.: ~4–6 GB) e **data da última atualização** quando a fonte informa
- **Selos** quando dá pra inferir das categorias/descrição: "Com missões", "Livre / kitchen sink" e "Bom pra servidor" (sem selo quando não dá pra saber)
- **Favoritos (coração ♥/♡ no card) e histórico de buscas** salvos no navegador (`localStorage`, sem conta), com remover/limpar; o histórico guarda busca de modpack **e** de mod específico (identificada com 🧩 + rótulo "Mod:"), clicável pra repetir cada uma no seu lugar; histórico antigo continua válido
- Sugestões de mods na mesma vibe e **shaders seguindo o tema com rigor**: tema forte (terror, cozy, fantasia/magia, realista, vanilla) só aceita shader que combina com o tema no título/descrição/categoria — popular genérico (BSL/Complementary/Photon) não atropela o tema e só aparece quando o prompt não tem tema visual claro
- **Shader compatível com a versão**: a versão alvo é o filtro selecionado, ou a do pack famoso citado no prompt (ex.: RLCraft = 1.12.2), ou a versão dominante dos packs resultantes; só entra shader com suporte exato a ela na API, com aviso na seção nos 3 idiomas. Filtro de versão/loader também vale pros mods sugeridos
- Busca separada de mod específico ("quero um mod de mochila"), também com autocomplete
- **Ícones em emoji** (bandeiras, chips ⚙️🧙👻🏰🍃, lupa, lua/sol, selos 📜🍲🖥️🧠, coração de favorito, downloads/RAM/data, seções, aviso e autocomplete). Em 28 dez 2026 foram testados ícones pixel art próprios estilo Minecraft, mas o dono do projeto rejeitou ("tá muito feio esses") e pediu a volta aos ícones antigos da v6 — sistema pixel removido por completo, mantidas as correções posteriores (shaders por tema/versão, histórico de mod, inglês)
- Visual neo-brutalista fofo, modo claro e escuro, logo/favicon, rodapé do criador; paleta clara suavizada em 28 dez 2026 (feedback: branco agressivo demais) — superfícies em creme/areia/pastéis aprofundados, sem branco puro, modo escuro inalterado

### Estimativa de RAM (honestidade)

A API de busca do Modrinth não informa tamanho nem contagem de mods do pack. A faixa exibida é uma **estimativa por heurística**: pack pesado conhecido do catálogo manual (ex.: All the Mods ~8–12 GB, RLCraft ~6–8 GB), categoria `lightweight`/`optimization` (~2–3 GB), `kitchen-sink` (~6–8 GB), contagem de mods citada na descrição quando existe, e combinação de categorias (tecnologia+magia+aventura ~4–6 GB). Serve para decidir rápido, não é medição.

### Índice semântico local (item "base gigante", primeira versão honesta)

`semantic-index.json` é um índice **TF-IDF + conceitos multilíngues** — **não são embeddings de IA**. Ele guarda 600 modpacks populares do Modrinth (título, descrição curta, categorias, versões, loaders, downloads, data) com vetores de termos ponderados por IDF, mais uma tabela de 30 conceitos (terror/horror/miedo, magia/magic, tecnologia/technology…) que liga sinônimos em PT/EN/ES. No navegador, o prompt vira um vetor no mesmo espaço e a similaridade de cosseno complementa e reranqueia a busca por palavras-chave (cards que vieram/casaram pelo índice ganham o selo "🧠 Índice semântico"). Sem backend e sem chave de API; o arquivo tem ~500 KB (~125 KB com gzip) e só é baixado na primeira busca. Se ele não carregar (ex.: abrir o `index.html` direto do disco), a busca por palavras-chave continua funcionando sozinha.

Para regenerar/atualizar o índice (usa só a API pública de busca do Modrinth):

```bash
python3 tools/build_semantic_index.py
```

Isso reescreve `semantic-index.json` na raiz. Ao publicar, suba `index.html`, `semantic-index.json` e `tools/build_semantic_index.py` juntos.

Limitações desta versão: o índice cobre só os 600 modpacks mais baixados das consultas do gerador (não a base inteira do Modrinth nem o CurseForge), os conceitos são mapeados à mão, e TF-IDF não entende frase nova como um modelo de embeddings entenderia. O próximo salto seria embeddings de verdade gerados offline e servidos como arquivo estático, ou um backend.

## Como rodar

Sirva a pasta com qualquer servidor estático (ex.: `python3 -m http.server`) e abra no navegador — assim o índice semântico carrega junto. Abrir o `index.html` direto do disco também funciona para a busca no Modrinth, só sem o índice local. Não precisa de chave de API (a API do Modrinth é pública).

A integração com a API do CurseForge segue pendente de aprovação manual da conta (as chaves retornam 403); por isso os famosos do CurseForge entram pelo catálogo manual com link oficial, sem caixa de chave no site.

## Testes de busca

- 28 dez 2026 (reversão de ícones): Pedro rejeitou os ícones pixel art e pediu os emojis da v6 de volta; reversão só dos ícones (sistema pixel removido por completo do código), preservando shaders por tema/versão, histórico de mod e inglês; conferido em screenshot claro/escuro/mobile e regressão de busca.
- 28 dez 2026 (feedback Pedro + Haridame): inglês "What don't you want?"; shaders na API viva — "modpack de terror coop" → Insanity, Hysteria, Spooklementary, Cursed Fog (todos com 1.20.1, versão dominante dos packs; nenhum BSL/Complementary/Photon), "RLCraft" → Amethyst, Vanilish, Butter, Verlixia (todos com suporte exato a 1.12.2, sem Photon), "cozy fazenda" → Pastel, Cozy & Light, WarmToon, Hearthglow (1.19.2), "tecnologia" sem tema visual → populares genéricos, "terror" com filtro 1.20.1 → mesmos shaders de terror com 1.20.1; histórico de mod específico entra identificado, repete a busca ao clicar, convive com histórico antigo e limpa junto; regressão Cave Horror em 1º no terror e RLCraft em 1º no prompt de temperatura.

- 28 dez 2026 (v1): 100 prompts (50 PT, 30 EN, 20 ES) rodando o código real contra a API do Modrinth: 64/100 → correções → 100/100, 0 erros.
- 28 dez 2026 (ranking): aceitação de terror em PT/EN/ES + typo (5 buscas, Cave Horror Project 1 em 1º nas 5), temas tecnologia/magia/skyblock/cozy/exploração com famosos no top 6, regressão temperatura/vida real (RLCraft em 1º), super-herói, pokemon/pokemom, demon slayer, exclusão sem pesca e filtros versão/loader/PC fraco — rodando o JS real contra a API viva.
- 28 dez 2026 (i18n): auditoria completa PT/EN/ES em navegador headless com resultados e favorito na tela, trocando de idioma e conferindo o texto extraído de todos os rótulos (chips, selects, tema, cards/selos, favoritos/histórico, status, rodapé, título) — sem rótulo em português restando em EN/ES, selects/favoritos preservados, sem overflow; regressão "terror" na API viva com Cave Horror Project 1 em 1º.
- 28 dez 2026 (v2): 17 buscas reais executando o JS do site contra a API viva — prompt de temperatura/vida real/progressão difícil, super-herói, demon slayer, pokemon, terror, cozy, tecnologia, exclusão (sem pesca), typos (pokemom/terrrror/maggia), EN, ES, filtros de versão/loader/PC fraco — **17/17 com modpacks, 0 erros**, com RAM/data/selos presentes nos cards. As 3 ordenações foram conferidas sobre a mesma busca (sem nova chamada). Favoritos/histórico conferidos com reload em navegador headless, claro e escuro, desktop e mobile, sem overflow horizontal.

## Ranking por popularidade (correção de 28 dez 2026)

Buscando "terror", a v2 devolvia packs obscuros do Modrinth e não trazia o Cave Horror Project 1 (6,3M de downloads no CurseForge, ~2,0M no Modrinth). A causa: a busca nunca consultava o termo traduzido sozinho ("horror") — só o texto cru em português ("terror", que no Modrinth só acha packs obscuros) e a frase combinada ("horror scary monsters", que retorna quase nada) — e o peso dos downloads no score era fraco demais.

Correções:

- Cada termo traduzido é consultado **sozinho, ordenado por downloads** (`index=downloads`, limite 20), em paralelo com o texto cru e a frase combinada por relevância (tema nomeado tipo "demon slayer"/"naruto" continua achando pelo título).
- Score único para todas as fontes: termos do tema que combinam + termo no título + bônus de palavra nomeada no título + `log10(downloads) × 10`. O índice semântico complementa com peso menor e não empurra pack obscuro acima de famoso do mesmo tema.
- Catálogo manual famoso entra pelo mesmo score (com bônus de curadoria quando os downloads ainda não foram coletados), mas só quando o **tema principal** do pack combina com o pedido — famoso de outro tema não entra (Cave Horror não aparece em busca de magia).
- Pack que existe nas duas plataformas (ex.: Cave Horror Project 1) vira **um card só**: downloads de cada fonte são mostrados rotulados ("2.0M downloads (Modrinth) · 6.3M no CurseForge"), nunca somados; o ranking usa o maior dos dois.

Resultado no teste de aceitação (sem filtros): "terror", "quero um modpack de terror", "horror", "miedo/terror" e o typo "terrrror" trazem **Cave Horror Project 1 em 1º**, seguido de DREAD, Fear Nightfall, Cave Horror Project 2, From the Fog Reimagined e the horrors in the fog.

### Catálogo manual expandido (terror)

Entradas novas/atualizadas com dados verificados em fonte pública em **28 dez 2026** (downloads são retrato dessa data e envelhecem):

| Pack | Downloads (CurseForge) | Atualizado | Loader/versão |
|---|---|---|---|
| Cave Horror Project 1 | 6,3M | 22 dez 2026 | Forge 1.20.1 |
| Fear Nightfall: Remains of Chaos | 2,9M | 20 dez 2026 | Forge 1.20.1 |
| DREAD - A Horror Survival Pack | 2,6M | 8 nov 2026 | Forge 1.19.2 |
| From the Fog Reimagined | 783,7 mil | 11 nov 2026 | Forge 1.20.1 |
| Cave Horror Project 2 | 318,5 mil | 15 jun 2026 | Forge 1.19.2 |

Fontes: páginas/listagens públicas do CurseForge de cada projeto (Cave Horror Project 1 conferido também no print do próprio usuário) e listagem pública de downloads do DREAD. As demais entradas do catálogo seguem sem downloads/data coletados (mostram 0/sem data, nunca número inventado).

### Limitação honesta: CurseForge inteiro não dá (ainda)

Não há como puxar **todos** os modpacks/mods do CurseForge automaticamente sem a API oficial com chave aprovada — a chave do dono do projeto segue retornando 403 aguardando aprovação manual do CurseForge. Raspar o site (scraping) não é um caminho que vamos usar. A ponte atual é: Modrinth ao vivo (onde muitos famosos também estão, inclusive o Cave Horror) + catálogo manual curado dos famosos do CurseForge com link oficial. Quando a API for aprovada, a integração entra e o catálogo manual pode ser aposentado aos poucos.
