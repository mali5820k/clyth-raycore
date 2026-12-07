// SPDX-FileCopyrightText: 2026 Muhammad H. Ali
// SPDX-License-Identifier: MIT
static void emit(uint32_t n) {if(fwrite(&n,4,1,stdout)!=1) exit(2);}
static void box(Rectangle r){emit((int)r.x);emit((int)r.y);emit((int)r.width);emit((int)r.height);}
int main(void){
    int32_t q[16];
    Color pixels[32*24]={0};
    Image image={pixels,32,24,1,PIXELFORMAT_UNCOMPRESSED_R8G8B8A8};
    targetImage=image;LoadFontDefault();
    while(fread(q,sizeof(q),1,stdin)==1){
        switch(q[0]){
        case 0:{
            emit(ColorToInt(ColorAlphaBlend(GetColor(q[1]),GetColor(q[2]),GetColor(q[3]))));
            Color packed;memcpy(&packed,q+1,4);emit(ColorToInt(packed));break;
        }
        case 1:{
            Rectangle a={q[1],q[2],q[3],q[4]},b={q[5],q[6],q[7],q[8]};
            Vector2 xy={q[9],q[10]};box(GetCollisionRec(a,b));emit(CheckCollisionPointRec(xy,a));
            emit(CheckCollisionPointCircle(xy,(Vector2){a.x,a.y},a.width));break;
        }
        case 2:{
            Rectangle r={q[1],q[2],q[3],q[4]};int flags=q[7];
            styleBorder=q[5];stylePad=q[6];styleAlignment=(flags&1)?TEXT_ALIGN_RIGHT:TEXT_ALIGN_LEFT;
            styleHeight=q[13];styleBar=q[14];mousePoint=(Vector2){q[8],q[9]};
            box(GetTextBounds(BUTTON,r));guiState=q[10];guiLocked=flags&8;guiSliderDragging=flags&16;
            mouseDown=flags&2;mouseReleased=flags&4;textState=-1;
            int activated=GuiButton(r,"button");emit(textState);emit(activated);
            guiState=STATE_NORMAL;guiLocked=false;guiSliderDragging=false;
            int scroll=q[12],focus=-1;GuiListViewEx(r,NULL,q[11],&scroll,NULL,&focus);emit(scroll);emit(focus);break;
        }
        case 3:{
            char s[56]={0};memcpy(s,q+3,q[1]);
            int at=q[2],bytes=0,code=63,icon=-1;
            if(at>=0&&at<q[1])code=GetCodepointNext(s+at,&bytes);
            const char *tail=GetTextIcon(s,&icon);
            emit(code);emit(bytes);emit(icon);emit(tail-s);break;
        }
        case 5:{
            Image g=defaultFont.glyphs[GetGlyphIndex(defaultFont,q[1])].image;
            emit(g.width);for(int row=0;row<10;row++){unsigned mask=0;
                for(int x=0;x<g.width;x++)if(((uint16_t*)g.data)[row*g.width+x]>>8)mask|=1u<<x;
                emit(mask);
            }break;
        }
        case 6:{
            char text[30]={0};memcpy(text,q+9,q[7]);textLineSpacing=q[5];
            DrawTextEx(defaultFont,text,(Vector2){q[1],q[2]},10*q[3],q[4],GetColor(q[6]));break;
        }
        case 4:{
            if(!q[5])ImageDrawLine(&image,q[1],q[2],q[3],q[4],GetColor(q[6]));
            else ImageDrawRectangleRec(&image,(Rectangle){q[1],q[2],q[3],q[4]},GetColor(q[6]));
            break;
        }}
    }
    for(size_t i=0;i<32*24;i++)emit(ColorToInt(pixels[i]));
    return ferror(stdin)?1:0;
}
