from groups import *
from build_release import *
def ringbase():
 orig=bytes(donor().data)
 out=patch_group_ring(patch_high_speed_dial(apply_manual_sync_delta(orig))[0])
 assert sha256(out).hexdigest()==RELEASE_SHA256
 return out
