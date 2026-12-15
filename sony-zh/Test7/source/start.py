from lcd import *
b=LCD(True,1 if "canon" in sys.argv else 3);u=b.u
b.scene(0);b.set(0x20000af9,2);b.set(0x20000828,3);b.scene(1);b.touch(0,0,2)
def snap(tag):
 b.capture(tag);print(tag,list(u.mem_read(0x1000f6c0,12)),list(u.mem_read(0x1000f6c0+51,6)))
snap('initial')
print([hex(b.read(x)) for x in (0x20000af9,0x20000be3,0x20000828,0x200000c9,0x20000db4,0x20000bdd,0x20000bde,0x20000b86,0x20000b70,0x20000ab7,0x1000ffbc,0x1000fa78)])
