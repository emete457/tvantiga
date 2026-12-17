# TV90 no celular (local, ligada ao YouTube)

O YouTube só aceita o player quando a página tem um endereço de verdade (http://localhost serve). Por isso o app roda de um mini-servidor local no próprio aparelho; depois de instalado, o cache guarda o app e só o vídeo vem do YouTube.

## Android (Termux)
1. Instale o Termux (F-Droid) e rode: `pkg install python`
2. Copie esta pasta para o celular e entre nela: `cd /sdcard/Download/tv90_mobile` (dê `termux-setup-storage` antes, se pedir)
3. `python servir.py`
4. No Chrome abra `http://localhost:8090` e use "Adicionar à tela inicial / Instalar app".

## iPhone/iPad
Use um app com Python e terminal (a-Shell, por exemplo), entre na pasta, rode `python3 servir.py` e abra `http://localhost:8090` no Safari. O iOS pausa apps em segundo plano, então pode ser preciso reiniciar o servidor.

## Alternativa: PC como servidor
`python servir.py --lan` e abra no celular o endereço "Na rede" que ele imprimir (mesmo Wi-Fi).

## Canais novos
- 61 CARTOON NETWORK e 62 FOX KIDS/JETIX estão definidos em `novos_canais.json` (playlists, vídeos ou buscas `ytsearchN:`).
- Para preencher/atualizar direto do YouTube: `pip install yt-dlp` e `python tv90-add-channels.py` (no PC ou no Termux).
- Os canais só aparecem na TV depois dessa execução. Rodar de novo ressincroniza com o YouTube.

- Cada fonte do `novos_canais.json` pode ter `contem` (palavras que o título precisa ter, para filtrar buscas), `min` (duração mínima em segundos) e `max` (limite de vídeos). Os "Intervalos" usam `min` baixo para aceitar blocos curtos.
- O resultado depende do que o YouTube achar: programas com poucos uploads terão poucos vídeos, e a busca pode trazer algo fora do tema. Ajuste `contem` ou troque a busca por uma playlist/canal que você conheça.

## Intervalos e partes
- Nos canais que têm vídeos de intervalo/comercial (a seção "Intervalos" do `novos_canais.json`), cada programa é seguido por um comercial sorteado do mesmo canal, de qualquer duração.
- Títulos com "Parte N" (também "Part N", "Pt N", "Parte 1/3") tocam em sequência: Parte 1, intervalo, Parte 2, intervalo, Parte 3. Entre partes do mesmo programa só entram intervalos de até 10 minutos.
- O programa sempre começa pela Parte 1 quando ela existe.
- Os demais canais (SBT, Globo etc.) não têm intervalos próprios e seguem como antes, só com as partes em sequência.
- Isso é independente dos comerciais temporizados (10–15 min) que já existiam e continuam desligados por padrão.

## Filtros dos canais novos (Cartoon Network e Fox Kids/Jetix)
O `tv90-add-channels.py` descarta, antes de gravar o catálogo:
- **Idioma:** títulos com sinais de espanhol, inglês, legendado ou português de Portugal, e títulos sem nenhum sinal de português brasileiro (dublado, episódio, temporada, parte, intervalo...). Se o YouTube informar o idioma do vídeo, ele também é usado.
- **Canais sobre os programas:** uploaders cujo nome contém o nome do canal, de um programa ou termos como fã, nostalgia, retrô, memórias, arquivo. Exceção: `canais_oficiais` (hoje, "Cartoon Network Brasil").
- **O que não é episódio nem comercial:** reações, análises, teorias, reviews, aberturas e encerramentos, entrevistas, bastidores, shorts, e (nos episódios) trailers, promos, vinhetas, clipes, cenas e afins.
- **Compilações passam,** de episódios ou de comerciais, em qualquer duração (maratonas, temporadas completas etc.).
- As fontes "Intervalos" não passam pelo filtro de canal, porque vêm de canais de arquivo.
- O resumo de cada fonte mostra quantos foram descartados e por quê. Para afrouxar, mude `exigir_marca_pt` para `false`.

## Canal 63 STARGAME
- Pega todos os vídeos do canal @fansdostargame2498: expande as playlists da aba "Playlists" e também lê a aba "Vídeos", sem nenhum filtro (`sem_filtros`). Vídeos repetidos entram uma vez só.
- Entre os episódios tocam comerciais do Multishow (fontes "Intervalos Multishow"), de qualquer duração; entre partes do mesmo episódio, só intervalos de até 10 min.
- A opção `anos: [1990, 2001]` descarta títulos que citam apenas anos fora dessa faixa. Títulos sem ano passam, porque não há como saber a data da exibição.
