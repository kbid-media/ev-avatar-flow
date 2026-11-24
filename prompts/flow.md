# Prompt do Google Flow (animar o frame inicial)

O take do Flow tem uns 8 segundos, e isso cabe no máximo umas **20 palavras** de fala.
Se a fala for maior, divida em partes, com um take para cada parte e o mesmo frame inicial.
O prompt vai em português, com a fala entre aspas.

```text
{enquadramento_pt} vertical 9:16, câmera fixa na altura do peito com uma aproximação lenta e suave. Manter exatamente o rosto, o corpo e a proporção da imagem inicial. {cenario_pt}. Usa {roupa_pt}.

Ele olha direto para a câmera com expressão simpática e confiante, gesticula com calma com as mãos {altura_maos} e termina com um sorriso leve.

Ele diz em português brasileiro, com calma e naturalidade: "{fala}"

Lábios sincronizados com a fala, piscadas naturais, mãos com cinco dedos e sem deformação, rosto sempre de frente ou levemente diagonal, nunca de perfil. Plano único sem cortes, sem legenda, sem texto na tela, sem música.
```

| Enquadramento | `{enquadramento_pt}` | `{altura_maos}` |
|---|---|---|
| Close | Close no rosto e ombros | um pouco abaixo do queixo, entrando no quadro de leve |
| Plano médio | Plano médio, da cintura para cima | na altura do peito |
| Plano americano | Plano americano, do meio das coxas até um pouco acima da cabeça, ele em pé | abertas na altura da cintura e do peito |

## Palavras difíceis

Se a fala tiver uma palavra de `palavras_criticas` na ficha, escreva a palavra do jeito indicado e acrescente uma linha:
`PRONÚNCIA: "Ventre" é dito como a palavra ventre (VEN-tri), com o R logo depois do T. Nunca "Vente".`

## Passo a passo para mandar para a pessoa (copiar assim, curto)

1. Abra o Flow e crie um vídeo a partir de imagem (frame inicial).
2. Suba o arquivo `frame_v1.png` que eu mandei.
3. Cole o prompt abaixo.
4. Formato vertical 9:16. Clique em gerar.
5. Para baixar: clique no ⚡ KbidFlow, ligue **Escolher os vídeos**, marque o que ficou melhor e clique em **Baixar 1 marcado** (sai em 1080p, em `Downloads\KbidFlow`). Me mande o caminho do arquivo (ou arraste o arquivo para cá).
