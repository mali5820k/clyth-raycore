// SPDX-FileCopyrightText: 2026 Muhammad H. Ali
// SPDX-License-Identifier: MIT
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <math.h>
#include "raylib.h"
#include "raygui.h"
static GuiState guiState;
static bool guiLocked, guiSliderDragging, mouseDown, mouseReleased;
static int styleBorder, stylePad, styleAlignment, styleHeight, styleBar, textState;
static Vector2 mousePoint;
#define PIXELFORMAT_UNCOMPRESSED_R5G5B5A1_ALPHA_THRESHOLD 50
#define BORDER 0
#define BASE 1
#define TEXT 2
int GuiGetStyle(int ctrl,int key) {
    if (key==TEXT_ALIGNMENT) return styleAlignment;
    if (key==TEXT_PADDING || (ctrl==LISTVIEW && key==LIST_ITEMS_SPACING)) return stylePad;
    if (key==BORDER_WIDTH) return styleBorder;
    if (ctrl==LISTVIEW && key==LIST_ITEMS_HEIGHT) return styleHeight;
    if (ctrl==LISTVIEW && key==SCROLLBAR_WIDTH) return styleBar;
    return key;
}
void GuiSetStyle(int ctrl,int key,int value) {(void)ctrl;(void)key;(void)value;}
Vector2 GetMousePosition(void) {return mousePoint;}
bool IsMouseButtonDown(int button) {(void)button;return mouseDown;}
bool IsMouseButtonReleased(int button) {(void)button;return mouseReleased;}
bool IsMouseButtonPressed(int button) {(void)button;return false;}
float GetMouseWheelMove(void) {return 0;}
static void GuiDrawRectangle(Rectangle b,int border,Color edge,Color fill) {(void)b;(void)border;(void)edge;(void)fill;}
static void GuiDrawText(const char *s,Rectangle b,int align,Color c) {(void)s;(void)b;(void)align;textState=(ColorToInt(c)-TEXT)/3;}
static void GuiTooltip(Rectangle b) {(void)b;}
static int GuiScrollBar(Rectangle b,int value,int min,int max) {(void)b;(void)min;(void)max;return value;}
/* The font oracle lets the original loader reconstruct its atlas and Font.
 * Only platform upload/allocation and the draw call cross this test boundary. */
#define TRACELOG(...)
static bool isGpuReady=true;
static Font defaultFont;
static int textLineSpacing;
static Image targetImage;
Texture2D LoadTextureFromImage(Image a){return (Texture2D){1,a.width,a.height,1,a.format};}
Image ImageFromImage(Image atlas,Rectangle r){
    int w=(int)r.width,h=(int)r.height; uint16_t *pixels=calloc((size_t)w*h,2);
    for(int y=0;y<h;y++)memcpy(pixels+y*w,(uint16_t*)atlas.data+((int)r.y+y)*atlas.width+(int)r.x,(size_t)w*2);
    return (Image){pixels,w,h,1,atlas.format};
}
void UnloadImage(Image a){free(a.data);}
Font GetFontDefault(void){return defaultFont;}
unsigned int TextLength(const char *s){return (unsigned int)strlen(s);}
void DrawTextCodepoint(Font f,int cp,Vector2 p,float size,Color tint){
    Image g=f.glyphs[GetGlyphIndex(f,cp)].image;
    int scale=(int)(size/f.baseSize);
    for(int y=0;y<g.height;y++) for(int x=0;x<g.width;x++)
        if(((uint16_t*)g.data)[y*g.width+x]>>8)
            for(int v=0;v<scale;v++) for(int u=0;u<scale;u++)
                ImageDrawPixel(&targetImage,(int)p.x+x*scale+u,(int)p.y+y*scale+v,tint);
}
