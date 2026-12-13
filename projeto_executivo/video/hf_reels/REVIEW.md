# REVIEW — Anúncio Jardins Lisboa (HyperFrames)

**Formato:** 1080×1920, 30 fps, 72,0 s, H.264 yuv420p bt709, AAC. Entrega: `../anuncio_jardins_lisboa_9x16_v2.mp4`.

## Decisões criativas
- Roteiro do briefing mantido, mas mais rápido: 15 cenas sobre uma grade de 110 BPM (132 batidas). Os cortes caem no índice da batida, arredondado ao quadro.
- O tour holográfico abre cada ambiente. A foto real entra por uma íris que se abre a partir do ambiente destacado no 3D.
- Cinco tipos de transição, cada um com uma causa:
  - whip entre fotos;
  - íris do holograma para a foto;
  - glitch na entrada do 3D;
  - troca com fade curto entre cenas;
  - cobertura de cor verde para a tela final.
- Entradas de título variadas: palavra por palavra com desfoque, cinza para branco, linha inteira e contador 0→400.
- O título fica parado depois de entrar.
- Uma palavra de destaque em dourado por título.
- Sem narração (não foi pedida). A trilha é a original de 110 BPM gerada antes; as faixas do catálogo HeyGen exigem login.
- Efeitos sonoros da biblioteca embutida do HyperFrames:
  - whoosh em 3 variações nos whips;
  - pop nos chips e itens da lista;
  - glitch na entrada do 3D;
  - riser e impacto no preço.
- Cada transiente cai 1 quadro depois da imagem.

## Medido vs. olhado
- `check`: ok. Avisos mantidos: `timeline_track_too_dense` em brand.html (14 chips temporizados; é intencional) e `container_overflow` informativo no bloco de cor da cena 14.
- Títulos movidos para a faixa inferior (y 1290–1610) a pedido, para não cobrir as fotos; o `check` avisa `outside_safe_zone` (a legenda do Reels/TikTok pode encostar no texto). Mantido de propósito.
- Som: −13,8 LUFS integrado e pico real de −1,2 dBTP após loudnorm, sem clipping. Foi medido, não ouvido.
- Folhas de revisão (beats, cortes e largura de celular) e o snapshot da íris foram olhados.

## Ponto mais fraco
- Cozinha e área gourmet só aparecem no holograma, porque não há fotos reais.
- Com mais tempo: fotos desses ambientes e uma narração gravada.
