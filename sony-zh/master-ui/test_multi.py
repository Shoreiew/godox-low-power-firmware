"""Exercise the actual LCD during Multi transitions, before any forced redraw."""
from testit import H, W, launch, params, press, toggle_power
from test_drawer import frame

OUT = H / 'output/multi'
OUT.mkdir(exist_ok=True)


def check(r):
    b = launch(r, 2)
    b.dir = OUT
    home = frame(b)
    home.save(OUT / f'{r}-off.png')
    b.capture(f'{r}-redraw')
    assert home.crop((0,30,320,172)) == frame(b).crop((0,30,320,172))
    box = home.crop((110,75,270,135)).getbbox()
    print('OFF', r, box)
    assert box[3]-box[1] == 32
    toggle_power(b)
    assert params(b,1)[0] == 20
    b.u.mem_write(W+3, bytes([97,100,100]))
    b.u.mem_write(0x1000fd80, bytes([9]))
    b.capture(f'{r}-wide')
    home = frame(b)
    for x,end,h in [(62,215,21),(215,320,19)]:
        a = home.crop((x,30,end,76)).getbbox()
        assert a[3]-a[1] == h and a[0]>0 and a[2]<end-x, a
    toggle_power(b)
    assert params(b,1)[0] == 225
    toggle_power(b)
    assert params(b,1)[0] == 97
    home = frame(b)
    saved = params(b,1)

    def pull(ys):
        frames = []
        for y in ys:
            b.touch(150,y,1)
            b.settle(1)
            grid = b.get(0x20000c88,4)
            bottom = b.read(grid+26,2)+1
            if 0 < bottom < 172:
                img = frame(b)
                bottom_crop = (0,max(30,bottom),310,172)
                assert img.crop(bottom_crop) == home.crop(bottom_crop), (r,y,bottom)
                frames.append((bottom,img))
        b.touch(150,ys[-1],2)
        b.settle(6)
        return frames
    pull([3,17,36,14,3])
    assert not b.get(0x20000db4)
    slides = pull([3,18,35,50,80,110,155])
    assert b.get(0x20000db4) and slides
    menu = frame(b)
    for bottom,img in slides:
        assert img.crop((10,0,310,bottom)) == menu.crop((10,172-bottom,310,172)), bottom
    slides[-2][1].save(OUT / f'{r}-slide.png')
    for _ in range(2):
        b.drag(154,155,154,5)
        if not b.get(0x20000db4):
            break
    assert not b.get(0x20000db4)
    home.save(OUT / f'{r}-before.png')
    frame(b).save(OUT / f'{r}-return.png')
    # A closed drawer returns focus to the group. The only changes are the
    # badge background and the bar highlight. SET restores the original frame.
    assert b.read(W+53) == 0 and params(b,1) == saved
    assert frame(b).crop((62,30,320,145)) == home.crop((62,30,320,145))
    press(b)
    assert frame(b).crop((0,30,320,172)) == home.crop((0,30,320,172))
    for thirds in (0,1):
        b.set(0x20000115,thirds)
        def drag(x,dx,delay):
            b.u.mem_write(W+3,bytes([60,1,1]))
            b.touch(x,150,1)
            b.call(0x8053410,delay)
            b.touch(x+dx,150,1)
            v=params(b,1)[0]
            b.touch(x+dx,150,2)
            assert params(b,1)[0] == v and v<128
            return v
        assert drag(150,8,100) == (57 if thirds else 59)
        slow=drag(115,32,100)
        assert slow == drag(205,32,100)
        fast=drag(115,32,0)
        assert 20 <= fast < slow < 60
        print('slow/fast',r,thirds,slow,fast)
        b.touch(135,150,1)
        b.touch(302,150,1)
        assert params(b,1)[0]==20
        b.call(0x8053410,100)
        b.touch(294,150,1)
        assert params(b,1)[0]==(23 if thirds else 21)
        b.touch(294,150,2)
    print('PASS Multi transitions and power',r)


if __name__ == '__main__':
    for model in (0,1):
        check(model)
