# Implementation and test provenance

All five application source units are native Clyth. The original rights holders, complete notices and license identifiers accompany the source package and generated application notices. The files mark the translated implementations as altered.

| Clyth implementation | Upstream sections and modifications |
|---|---|
| `geometry.clyth` | raylib `raymath.h` Clamp and `rshapes.c` CheckCollisionPointRec, CheckCollisionPointCircle and GetCollisionRec. Integer logical pixel geometry widens coordinates for safe extent arithmetic. |
| `canvas.clyth` | raylib `rtextures.c` GetColor/ColorToInt, integer ColorAlphaBlend, ImageDrawLine, and rectangle clipping in ImageDrawRectangleRec. Clyth provides an owned contiguous RGBA vector, clips line iteration on the major axis and avoids signed-shift overflow. Rectangle fills ignore zero-width/height regions. |
| `text.clyth` | raylib `rtext.c` GetCodepointNext. A counted input and checked read boundaries support embedded NUL and truncated input. |
| `font.clyth` | raylib `rtext.c` LoadFontDefault bitmap and advance data for 224 glyphs, fallback behavior from GetGlyphIndex, and the integer-scale subset of DrawTextEx layout. `tests/glyph-data.py` converts the upstream atlas into packed rows for this Clyth representation. Clyth writes directly into a software framebuffer. |
| `controls.clyth` | raygui `src/raygui.h` GuiButton update, GetTextBounds, GuiListViewEx viewport and pointer hit, and GetTextIcon. Control inputs and styles arrive explicitly. Integer row calculations replace repeated hit scanning. |
| `tests/` | The test-only adapter builds original C functions from the sealed distribution source kit, retaining the upstream execution for rasterization, atlas loading, layout and button state. Input generation, output checking, package glue, and the demonstration are original Clyth project work, except the documented derived atlas conversion. |

The raylib snapshot is 5.5 at `c1ab645ca298a2801097931d1079b10ff7eb9df8`, by Ramon Santamaria and contributors under Zlib. [Pinned raylib source](https://github.com/raysan5/raylib/tree/c1ab645ca298a2801097931d1079b10ff7eb9df8)

The raygui snapshot is 4.0 at `25c8c65a6e5f0f4d4b564a0343861898c6f2778b`, by Ramon Santamaria and contributors under Zlib. [Pinned raygui source](https://github.com/raysan5/raygui/blob/25c8c65a6e5f0f4d4b564a0343861898c6f2778b/src/raygui.h)

Original Clyth modifications remain under the project MIT license. Original notices are in `licenses/raylib-LICENSE` and `licenses/raygui-LICENSE`.
