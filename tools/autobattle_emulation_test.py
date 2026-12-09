import struct
from unicorn import *
from unicorn.x86_const import *
import build3 as B
code=open('cave3.bin','rb').read(); CAVE=B.CAVE
uc=Uc(UC_ARCH_X86,UC_MODE_64)
uc.mem_map(CAVE&~0xfff,0x2000); uc.mem_write(CAVE,code)
for a in (B.GETINST,B.ISDEAD,B.GETNOW,B.DEF,0x7fff0000,B.KLASS):
    try: uc.mem_map(a&~0xfff,0x1000)
    except Exception: pass
STK=0x10000000; uc.mem_map(STK,0x10000)
H=0x20000000; uc.mem_map(H,0x100000)
w64=lambda a,v: uc.mem_write(a,struct.pack('<Q',v)); w32=lambda a,v: uc.mem_write(a,struct.pack('<i',v))
mgr=H; ctrl=H+0x1000; groups=H+0x2000
w64(mgr+0x88,ctrl); w64(ctrl+0x30,groups); w32(groups+0x18,2)
db={}; nxt=[H+0x10000]
def mk(uid,side,hp,df,aff=(100,100,100),dead=False,flag=0):
    a=nxt[0]; nxt[0]+=0x200
    w32(a+0x10,uid); w32(a+0x14,side); uc.mem_write(a+0xe8,bytes([flag]))
    db[a]=dict(uid=uid,hp=hp,aff=aff,dead=dead); db[('u',uid)]=df; return a
def arr(addr,cs):
    w32(addr+0x18,len(cs))
    for i,c in enumerate(cs): w64(addr+0x20+8*i,c)
def setup(party,enemies):
    arr(H+0x3000,party); arr(H+0x4000,enemies); w64(groups+0x20,H+0x3000); w64(groups+0x28,H+0x4000)
def ret():
    rsp=uc.reg_read(UC_X86_REG_RSP); r=struct.unpack('<Q',uc.mem_read(rsp,8))[0]
    uc.reg_write(UC_X86_REG_RSP,rsp+8); uc.reg_write(UC_X86_REG_RIP,r)
def hook(uc,addr,size,ud):
    g=lambda r: uc.reg_read(r)
    if addr==B.GETINST: uc.reg_write(UC_X86_REG_RAX,mgr); ret()
    elif addr==B.ISDEAD: uc.reg_write(UC_X86_REG_RAX,1 if db[g(UC_X86_REG_RCX)]['dead'] else 0); ret()
    elif addr==B.GETNOW:
        c=db[g(UC_X86_REG_RCX)]; k=g(UC_X86_REG_EDX)&0xffffffff
        assert g(UC_X86_REG_R8)&0xffffffff==0
        v=c['hp'] if k==0 else c['aff'][k-8]
        uc.reg_write(UC_X86_REG_RAX,v&0xffffffff); ret()
    elif addr==B.DEF: uc.reg_write(UC_X86_REG_RAX,db[('u',g(UC_X86_REG_ECX)&0xffffffff)]&0xffffffff); ret()
for a in (B.GETINST,B.ISDEAD,B.GETNOW,B.DEF): uc.hook_add(UC_HOOK_CODE,hook,begin=a,end=a+1)
def run(side=2,flag=0):
    sp=STK+0x8000-8; uc.mem_write(sp,struct.pack('<Q',0x7fff0000))
    regs={UC_X86_REG_RSP:sp,UC_X86_REG_RCX:side,UC_X86_REG_RDX:flag,UC_X86_REG_RBX:1,UC_X86_REG_RSI:2,UC_X86_REG_RDI:3,UC_X86_REG_R12:4,UC_X86_REG_R13:5,UC_X86_REG_R14:6,UC_X86_REG_R15:7,UC_X86_REG_RBP:8}
    for k,v in regs.items(): uc.reg_write(k,v)
    uc.emu_start(CAVE,0x7fff0000)
    ok=all(uc.reg_read(k)==v for k,v in regs.items() if k not in(UC_X86_REG_RSP,UC_X86_REG_RCX,UC_X86_REG_RDX)) and uc.reg_read(UC_X86_REG_RSP)==sp+8
    return uc.reg_read(UC_X86_REG_EAX),ok
P=[mk(1,1,50,5),mk(2,1,50,5)]
def t(name,E,exp,**k):
    setup(P,E); r=run(**k); print(name,r,'expect',exp,'OK' if r==(exp,True) else '<<<<< FAIL')
# value = hp*def*100/min(100,aff slash/thrust/shock) floor aff 10
EA=mk(10,2,100,10,(50,100,100))   # 2000
EB=mk(11,2,100,10,(100,80,100))   # 1250
EC=mk(12,2,100,10,(150,150,150))  # weakness ignored: 1000
t('50% vs 20% vs weak-ignored',[EA,EB,EC],12)
t('similar stats, 50% resist loses to 20% resist',[EA,EB],11)
t('equal stats no resist ties leftmost',[mk(20,2,60,10),mk(21,2,60,10)],20)
t('resist exactly cancels a hp gap: 120hp/50%=2400 vs 100hp/80%... ',[mk(30,2,120,10,(100,100,50)),mk(31,2,100,10,(100,90,100))],31)
t('best of three used (min)',[mk(40,2,100,10,(90,60,80)),mk(41,2,100,10,(100,100,70))],41)  # 1667 vs 1429? 40:100*10*100/60=1666 ;41:1428 -> 41
t('immune floor aff0 -> x10',[mk(50,2,100,10,(0,100,100)),mk(51,2,1001,10)],51)  # 10000 vs 10010? 50:10000 51:10010 -> 50
t('dead skipped',[mk(60,2,1,1,dead=True),mk(61,2,5,5)],61)
t('none',[],0)
