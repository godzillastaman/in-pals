import { z } from 'zod';

const hexColor = z.string().regex(/^#[0-9a-fA-F]{6}$/);
const part = z.string().nullable().default(null);

/** 板の顔とバイザーの表情。画像の左上から右へ、上の段から下の段への順 */
export const EXPRESSIONS = [
  'idle', 'blink', 'happy', 'angry',
  'sad', 'surprised', 'wink', 'sleepy',
  'smug', 'confused', 'love', 'dizzy',
  'error', 'loading', 'talk_open', 'talk_half',
] as const;
export type Expression = (typeof EXPRESSIONS)[number];

export const AvatarConfigSchema = z.object({
  version: z.literal('1.0').default('1.0'),
  body: z.string().default('pal_03'),
  style: z.enum(['clay', 'toon']).default('clay'),
  // Zod 4 では .default({}) だと中の初期値が入らないので .prefault を使う
  colors: z
    .object({
      skin: hexColor.default('#b9a7f5'),
      primary: hexColor.default('#f1ecff'),
      accent: hexColor.default('#ff8fb8'),
      hair: hexColor.default('#b9a7f5'),
    })
    .prefault({}),
  // 部品は、同じ名前の socket_* に付く。face、head_top、face_eyes、face_mouth は、頭の部品が持つソケットに付く
  parts: z
    .object({
      head: z.string().nullable().default('head_pal_01'),
      // 立体の顔(face_cute_01 など)か、板の顔(face_decal_01)。顔を持つ頭(ロボ)には socket_face がないので、付かない
      face: z.string().nullable().default('face_cute_01'),
      head_top: part,
      face_eyes: part,
      face_mouth: part,
      back: part,
      hand_L: part,
      hand_R: part,
    })
    .prefault({}),
});

export type AvatarConfig = z.infer<typeof AvatarConfigSchema>;
