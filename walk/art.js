/* same old samsara · the art sheet
   One picture (walk/stand-art.webp) holds everything in the 3D world that is real artwork and not a built shape:
   the three shirts with their real prints, the beanie, the jewelry, and the words on the stand's sign and the tent's banner.
   _build/art-dev.html draws it. Each entry here is where a picture sits on the sheet, in pixels: x, y, width, height.
   Move or resize one here and the drawing page and the shapes both follow (then make the sheet again, see _build/README.md). */
export const SHEET = [1024, 512];
export const ART = {
  crew: [0, 0, 256, 256], hoodie: [256, 0, 256, 256], tee: [512, 0, 256, 256], beanie: [768, 0, 176, 192],
  sign: [0, 256, 512, 140], banner: [0, 400, 512, 82],
  fringe: [512, 256, 120, 232], alien: [636, 256, 136, 152], monstera: [776, 256, 136, 112], key: [916, 256, 56, 112],
  rope: [636, 412, 92, 92], strands: [732, 412, 92, 92],
};
/** where a picture is on the sheet, 0..1: left, top, right, bottom (a hair inside its edge, so its neighbour never shows) */
export function artUV(name) {
  const [x, y, w, h] = ART[name], e = 0.75;
  return [(x + e) / SHEET[0], (y + e) / SHEET[1], (x + w - e) / SHEET[0], (y + h - e) / SHEET[1]];
}
