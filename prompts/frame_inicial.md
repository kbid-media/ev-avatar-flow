# Prompt do frame inicial (GPT Image 2.6 no Higgsfield)

Modelo: `gpt_image_2_6` · `aspect_ratio: 9:16` · `quality: high` · `resolution: 2k` · `batch_size: 1`
Referências (`image_references`), nesta ordem: `sheet.jpg`, a segunda foto da ficha e `rosto.jpg`.
Custo medido em 23/11/2026: 4 créditos por pedido com batch 2 (só veio 1 imagem). Sempre conferir com `estimate_image_cost`.

Troque os campos `{...}` pelos dados da `ficha.json` e do briefing. O prompt vai em inglês porque o modelo segue melhor.

```text
Photorealistic vertical 9:16 studio photo of the exact same man shown in the reference photos (same face, same identity). Use the standing full-body figure on the left of the character sheet as the reference for BODY PROPORTION: {dna_en}. Framing: {enquadramento_en}, facing the camera or slightly diagonal, never in profile. {expressao_en}. {pose_en}. Wearing {roupa_en}. Background: {cenario_en}. Soft studio key light, 50mm lens, shallow depth of field, natural skin texture. No text, no watermark.
```

## Enquadramentos (`{enquadramento_en}`)

| Pedido | Texto |
|---|---|
| Close | close-up from the chest up, head and shoulders filling the frame |
| Plano médio | medium shot from the waist up |
| Plano americano | American shot (from mid-thigh to slightly above the head), standing |
| Corpo inteiro | full-body shot, head to toe, standing, shoes visible |

## Padrões

- `{expressao_en}`: `Friendly expression with a light closed-mouth smile, looking into the lens`
  (boca fechada: o Flow anima a fala a partir daí).
- `{pose_en}`: `Arms relaxed at his sides with natural hands, five fingers each`
  (sentado: `Seated, hands resting together on the table, natural hands, five fingers each`).

## Exemplo aprovado

`exemplos/davi_frame_plano_americano.jpg`: Davi em plano americano, aprovado em 23/11/2026.
Foi o frame que acertou a proporção do corpo que o Flow tinha afinado e alongado.
