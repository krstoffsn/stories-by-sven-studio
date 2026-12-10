// Data contract for characters (cast.json). Shared by the browser engine and the Node validator.
import { z } from "zod";

const hex = z.string().regex(/^#[0-9a-fA-F]{6}$/, "expected a #rrggbb colour");
export const HAIR_STYLES = ["sidePart", "bob", "long", "ponytail", "tufts", "bun", "curly", "spikyTop", "bald", "beanie", "rainHat", "afro", "mohawk", "pigtails", "topHat", "longStreak", "bunStreak", "sidePartStreak", "crop", "quiff", "braids", "wavy", "buzz", "curtains", "highBun", "cropStreak", "wavyStreak", "ponytailStreak", "puffCurls", "clawUpdo", "messyWave", "silverBob", "shortCrop", "longBangs", "shortCurls", "spaceBuns", "sideBraid", "fauxhawk", "afroPuffs", "boxBraids", "curlyTop"] as const;
export const EXTRAS = ["glasses", "sunglasses", "cap", "backpack", "headphones", "apron", "crossbag", "watch", "earrings", "scarf", "lanyard", "hood", "hoodUp", "visor", "fannyPack", "whistle", "brimHat", "satchel", "coatTails", "brace", "headband", "hairClip", "bow", "bandana", "bobbleBeanie"] as const;
export const FEATURES = ["stubble", "beard", "mustache", "freckles", "mole", "wrinkles", "lashes", "rosy", "tired"] as const;

const torso = z.discriminatedUnion("kind", [
  z.object({ kind: z.literal("plain"), color: hex }).strict(),
  z.object({ kind: z.literal("varsity"), color: hex, strip: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("stripes"), color: hex, color2: hex, bands: z.number().int().min(2).max(12).optional() }).strict(),
  z.object({ kind: z.literal("plaid"), color: hex, color2: hex }).strict(),
  z.object({ kind: z.literal("coat"), color: hex, trim: hex }).strict(),
  z.object({ kind: z.literal("hoodie"), color: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("zipJacket"), color: hex, inner: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("blazer"), color: hex, shirt: hex, tie: hex.optional(), pin: hex.optional() }).strict(),
  z.object({ kind: z.literal("buttonShirt"), color: hex, check: hex.optional(), collar: hex.optional() }).strict(),
  z.object({ kind: z.literal("graphicTee"), color: hex, ink: hex, motif: z.enum(["wave", "sun", "star", "anchor", "bolt", "heart"]) }).strict(),
  z.object({ kind: z.literal("cardigan"), color: hex, inner: hex, trim: hex.optional() }).strict(),
  z.object({ kind: z.literal("puffer"), color: hex, inner: hex.optional() }).strict(),
  z.object({ kind: z.literal("windbreaker"), color: hex, color2: hex, inner: hex.optional(), innerStripe: hex.optional() }).strict(),
  z.object({ kind: z.literal("tracksuit"), color: hex, stripe: hex, inner: hex.optional() }).strict(),
  z.object({ kind: z.literal("scrubs"), color: hex }).strict(),
  // 2026-12-06 (user: more outfit variety)
  z.object({ kind: z.literal("overalls"), color: hex, inner: hex, button: hex.optional() }).strict(),
  z.object({ kind: z.literal("vest"), color: hex, inner: hex }).strict(),
  z.object({ kind: z.literal("jersey"), color: hex, color2: hex, number: z.number().int().min(0).max(99) }).strict(),
  z.object({ kind: z.literal("flannel"), color: hex, color2: hex, inner: hex }).strict(),
]);

export const characterDef = z.object({
  skin: hex,
  hair: z.object({ style: z.enum(HAIR_STYLES), color: hex, accent: hex.optional() }).strict(),
  /** overall size: kids about 0.82 of an adult */
  scale: z.number().min(0.5).max(1.3).optional(),
  face: z.object({ eyeStyle: z.enum(["round", "almond", "sleepy", "small"]).optional(), eyeColor: hex.optional(), browColor: hex.optional(), browStyle: z.enum(["thin", "thick", "arched"]).optional() }).strict().optional(),
  outfit: z.object({
    torso,
    sleeves: z.object({ color: hex, length: z.number().min(0).max(1).optional(), cuff: hex.optional() }).strict().optional(),
    legs: z.object({
      color: hex, length: z.number().min(0).max(1).optional(), shoes: hex.optional(),
      style: z.enum(["jeans", "chinos", "joggers", "slacks", "skirt", "pajama", "cargo"]).optional(), tights: hex.optional(),
      shoeStyle: z.enum(["sneaker", "boot", "loafer", "flat", "slides", "hightop"]).optional(), sole: hex.optional(), accent: hex.optional(), mud: z.boolean().optional(),
    }).strict(),
  }).strict(),
  extras: z.array(z.object({ kind: z.enum(EXTRAS), color: hex.optional(), color2: hex.optional() }).strict()).optional(),
  features: z.array(z.enum(FEATURES)).optional(),
  featureColor: hex.optional(),
  /** 2026-12-08 Blender pipeline: a GLB under public/ (blender/characters/*.py) that replaces the body, clothes and hair;
   *  skin and face still come from this entry (the face is painted on the model's "Face" material) */
  model: z.string().regex(/\.glb$/).optional(),
}).strict();

export const castFile = z.record(z.string().regex(/^[a-z][a-zA-Z0-9_]*$/), characterDef);
export type CharacterDef = z.infer<typeof characterDef>;
export type CastFile = z.infer<typeof castFile>;
