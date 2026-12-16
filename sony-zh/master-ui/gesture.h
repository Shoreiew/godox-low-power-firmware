static void zoom_window(void) {
    unsigned mask = visible_mask();
    W->top = first_group(mask);
    if (count_bits(mask) > 2 && next_group(W->top, 1, mask) != W->sel)
        W->top = W->sel;
}
static void open_zoom(void) {
    unsigned mask = visible_mask() & ~1u;
    if (!mask)
        return;
    W->panel = 2;
    W->origin = W->sel;
    W->sel = next_group(W->sel, 0, mask);
    W->focus = 0;
    Q->tap = 0;
    zoom_window();
    refresh();
}
static void zoom_move(int d) {
    unsigned mask = visible_mask() & ~1u;
    if (!mask)
        return;
    W->sel = next_group(W->sel, d, mask);
    W->focus = 0;
    if (count_bits(visible_mask()) <= 2)
        zoom_window();
    else if (W->sel != W->top && next_group(W->top, 1, visible_mask()) != W->sel)
        W->top = d > 0 ? next_group(W->sel, -1, visible_mask()) : W->sel;
    refresh();
}
static unsigned zoom_hit(int y) {
    unsigned m = visible_mask();
    if (y < 30 || (y >= 101 && !(m & (m - 1))))
        return 0;
    return next_group(W->top, y >= 101, m);
}
static int detail11(int x, int y, int down) {
    int zoom = W->panel == 2;
    if (!W->press) {
        if (!down)
            return 1;
        W->press = 1;
        W->moved = 0;
        W->x = x;
        W->y = y;
        if (!zoom && y >= 40)
            W->focus = x < 160 ? 2 : 3;
        refresh();
    }
    int dy = W->y - y, dx = x - W->x;
    if (zoom) {
        unsigned mask = visible_mask() & ~1u;
        if (!mask) {
            close11();
            return 1;
        }
        if (!W->moved && W->x < 48 && dx > 42 && dx > magnitude(dy))
            W->moved = 3;
        if (W->moved != 2 && W->moved != 3 && magnitude(dy) >= 35 &&
            magnitude(dy) > magnitude(dx)) {
            zoom_move(dy > 0 ? 1 : -1);
            W->y = y;
            W->moved = 1;
        } else if ((!W->moved || W->moved == 2) && W->x >= 54 && magnitude(dx) >= 5 &&
                   magnitude(dx) >= magnitude(dy) + 3) {
            unsigned g = zoom_hit(W->y);
            if (g) {
                W->sel = g;
                W->focus = 4;
                W->moved = 2;
                int target = (bound(x - 86, 0, 152) * 9 + 76) / 152;
                change10(target - (int)zoom_choice(g - 1), 0);
            }
        }
    } else if (magnitude(dy) >= 16 && W->y >= 40) {
        change10(dy / 16, 0);
        W->y = y;
        W->moved = 1;
    }
    if (!down) {
        W->press = 0;
        if (W->moved == 3)
            close11();
        else if (!W->moved) {
            if (W->y < (zoom ? 30 : 40)) {
                if (zoom ? (W->x >= 177 && W->x <= 223) : W->x > 251)
                    close11();
                return 1;
            }
            if (zoom) {
                if (W->x < 49) {
                    open_quick();
                    return 1;
                }
                unsigned g = zoom_hit(W->y);
                if (!g)
                    return 1;
                W->sel = g;
                W->focus = 4;
                if (W->x < 96 || W->x >= 268)
                    change10(W->x < 96 ? -1 : 1, 0);
                else
                    refresh();
            } else if (W->y < 81 || W->y > 131)
                change10(W->y < 81 ? 1 : -1, 0);
        }
    }
    return 1;
}
static void power_drag(int x) {
    int dx = x - Q->prev;
    if (!dx)
        return;
    unsigned now = lv_tick_get(), dt = now - Q->sample;
    Q->sample = now;
    Q->prev = x;
    int speed = dt && magnitude(dx) * 2 >= (int)dt ? (magnitude(dx) >= (int)dt ? 5 : 3) : 1;
    int span = MEM8(0x20000115) ? 14 : 10;
    int sum = dx * speed + ((dx < 0) == (Q->carry < 0) ? Q->carry : 0);
    int delta = sum / span;
    Q->carry = sum % span;
    if (delta)
        change10(delta, 0);
}
static int wheel_touch(int x, int y, int down) {
    if (!wheel_live()) {
        W->press = 0;
        return 0;
    }
    start10();
    if (W->panel)
        return detail11(x, y, down);
    if (!W->press) {
        if (!down || y < 30 || STATE->pressed)
            return 0;
        W->press = 1;
        W->x = Q->prev = x;
        W->y = y;
        W->moved = Q->carry = 0;
        Q->sample = lv_tick_get();
        return 1;
    }
    int dx = x - W->x, dy = W->y - y, ax = magnitude(dx), ay = magnitude(dy);
    if (!W->moved && (ax >= 9 || ay >= 9)) {
        Q->tap = 0;
        if (ax > ay && W->x >= 286 && dx < 0)
            W->moved = 3;
        else if (ay > ax && W->x < 64) {
            W->moved = 1;
            W->focus = 0;
        } else if (ax >= ay && W->x >= 64 && W->y >= 76) {
            W->moved = 2;
            W->focus = 1;
            refresh();
        } else
            W->moved = 4;
    }
    if (W->moved == 1 && ay >= 32) {
        change10(dy / 32, 0);
        W->y -= dy / 32 * 32;
    }
    if (W->moved == 2)
        power_drag(x);
    if (!down) {
        W->press = 0;
        if (W->moved == 3 && dx <= -44)
            open_zoom();
        if (!W->moved) {
            if (W->x < 64 || !visible_mask()) {
                open_quick();
                return 1;
            }
            if (W->y < 76) {
                Q->tap = 0;
                if (W->x < 230) {
                    W->panel = 1;
                    W->focus = W->x < 150 ? 2 : 3;
                    refresh();
                } else
                    open_zoom();
            } else {
                W->focus = 1;
                if (W->y < 132 && (W->x < 114 || W->x >= 269)) {
                    Q->tap = 0;
                    change10(W->x < 114 ? -1 : 1, 0);
                } else {
                    unsigned now = lv_tick_get();
                    if (Q->tap == W->sel + 1 && now - Q->tapTime <= 340) {
                        Q->tap = 0;
                        change10(0, 1);
                    } else {
                        Q->tap = W->sel + 1;
                        Q->tapTime = now;
                        refresh();
                    }
                }
            }
        }
    }
    return 1;
}
static void wheel_key(int d, int down) {
    start10();
    int click = !down && W->key;
    W->key = down;
    if (d || click)
        Q->tap = 0;
    if (!visible_mask()) {
        if (click)
            open_quick();
        return;
    }
    if (W->panel == 2) {
        if (d) {
            if (W->focus == 4)
                change10(-bound(d, -3, 3), 0);
            else
                zoom_move(bound(d, -3, 3));
        }
        if (click) {
            W->focus = W->focus ? 0 : 4;
            refresh();
        }
        return;
    }
    if (d)
        change10(dial_delta(-bound(d, -3, 3), W->focus, 0), 0);
    if (click) {
        if (W->panel == 1) {
            if (W->focus == 3)
                close11();
            else
                W->focus = 3;
        } else
            W->focus = (W->focus + 1) % 4;
        refresh();
    }
}
