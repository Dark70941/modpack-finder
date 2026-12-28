# Modpack Finder (protótipo)

Site onde a pessoa descreve, em português e com as próprias palavras, o modpack de Minecraft que quer jogar — e também o que **não** quer nele. O site busca modpacks, mods e shaders reais na API pública do [Modrinth](https://modrinth.com) e devolve os que combinam com a vibe pedida, com imagem, descrição e link oficial de download.

## O que já funciona neste protótipo

- Prompt livre em português ("quero tecnologia e exploração, visual bonito") traduzido para termos/categorias de busca
- Campo "o que você NÃO quer" — filtra resultados indesejados e orienta como remover um mod com segurança (checando dependências)
- Filtros de versão do Minecraft, loader (Fabric/Forge/NeoForge/Quilt) e força do PC (leve vs. pesado)
- Sugestões de mods na mesma vibe do pedido
- Sugestões de shaders (leves para PC fraco, realistas para PC forte)
- Busca separada de mod específico ("quero um mod de mochila")
- Cards com ícone, descrição, categorias, downloads, versões, link oficial e link de vídeos no YouTube

## Como rodar

É um arquivo só: abra o `index.html` no navegador. Não precisa de servidor nem de chave de API (a API do Modrinth é pública).

## Ideias para evoluir

- Interpretar o prompt com IA de verdade (embeddings/RAG sobre a base de mods)
- Ler a lista de mods dentro de cada modpack e avisar exatamente qual remover e o que depende dele
- Compatibilidade automática: só sugerir mods da mesma versão/loader do modpack escolhido
- Galeria de imagens e vídeos embutidos nos cards
- Conta do usuário com favoritos e histórico
