#include <stdint.h>
#include "texts.h"
#define RD(a) (*(volatile uint8_t *)(a))
typedef struct {
    int16_t x, y, x2, y2;
} Rect;
typedef struct {
    const void *font;
    uint32_t data[2];
    uint16_t color;
    uint8_t rest[14], align, tail[3];
} Style;
_Static_assert(sizeof(Style) == 32, "LVGL style size");
extern void original(void *, const Style *, const Rect *, const uint8_t *, void *);
// Temporary glyph codes never escape this call. No LVGL object mutation, no heap.
int metric(void *font, uint16_t *d, unsigned ch, unsigned next) {
    if (ch - FIRST >= TOTAL)
        return 0;
    unsigned w = widths[ch - FIRST];
    d[2] = w;
    d[3] = w;
    d[4] = w;
    d[5] = 0;
    d[6] = (26 - w) / 2;
    ((uint8_t *)d)[14] = 1;
    return 1;
}
const uint8_t *bitmap(void *font, unsigned ch) {
    ch -= FIRST;
    if (ch >= TOTAL)
        return 0;
    return chars[ch];
}
static const struct {
    void *metric, *bitmap;
    short line, base;
    unsigned attributes, data, fallback, user;
} face = {metric, bitmap, 26, 0, 0x1fe00};
void translate(void *ctx, const Style *s, const Rect *r, const uint8_t *t, void *hint) {
    if (t && s->font && *t >= 'A' && *t < 0xf0 && t[1]) {
        const uint8_t *p = words;
        while (*p) {
            const uint8_t *a = p, *b = t;
            while (*a && *a == *b) {
                a++;
                b++;
            }
            if (!*a && !*b) {
                Style z = *s;
                Rect box = *r;
                int diff = ((const uint16_t *)s->font)[4] - 26;
                z.font = &face;
                z.align = 2;
                box.y += diff / 2;
                box.y2 = box.y + 27;
                if (p < words + GROUP_END) {
                    int brand = RD(0x200000bc);
                    int active = brand >= 1 && brand <= 7 && brand != 6 &&
                                 RD(0x20000be3 + 4 * IS_R) == 1 &&
                                 (RD(0x20000af9 + 2 * IS_R) & 3) != 2;
                    z.color = !active ? 0x73ae : RD(0x1000ff84) == 165 ? 0xfea0 : 0xffff;
                }
                if (p >= words + GROUP_END &&
                    ((uintptr_t)s->font == (IS_R ? 0x80aa09c : 0x80ab66c) ||
                     (IS_R && (uintptr_t)s->font == 0x8099c80)) &&
                    RD(0x20000be3 + 4 * IS_R) == 1 && (RD(0x20000af9 + 2 * IS_R) & 3) == 2)
                    z.color = 65535;
                if (IS_R && RD(0x1000fcda) == 5 && (RD(0x20000afb) & 3) == 2 &&
                    RD(0x1000fb2a) == 1 && t[0] == 0xe9 && t[1] == 0x80 && t[2] == 0xa0)
                    z.color = 0x73ae;
                const uint8_t *text = a + 1;
                if (r->x == 132 && r->x2 == 180 && r->y == 3 && t[0] == 'S' && t[1] == 't' &&
                    t[2] == 'e' && t[3] == 'p' && !t[4] && (RD(0x20000af9 + 2 * IS_R) & 3) == 2) {
                    static const uint8_t compact[] = {COMPACT, COMPACT + 1, 0};
                    text = compact;
                    box.y = 0;
                    box.y2 = 25;
                }
                original(ctx, &z, &box, text, 0);
                return;
            }
            while (*a++) {
            }
            while (*a++) {
            }
            p = a;
        }
    }
    original(ctx, s, r, t, hint);
}
