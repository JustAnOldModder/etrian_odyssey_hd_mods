from keystone import *
CAVE=0x18193fae0
GETINST=0x1819c8070; ISDEAD=0x181ce3350; KLASS=0x182de8da0
GETNOW=0x181ce22d0; DEF=0x1820598b0
def asm(code,addr):
    ks=Ks(KS_ARCH_X86,KS_MODE_64); b,_=ks.asm(code,addr); return bytes(b)
def src(disp):
    res="mov dword ptr [rsp + 0x30], 100\n"
    for k in (8,9,10):
        res+=f"""
mov rcx, r15
mov edx, {k}
xor r8d, r8d
call {hex(GETNOW)}
cmp eax, dword ptr [rsp + 0x30]
jge skip{k}
mov dword ptr [rsp + 0x30], eax
skip{k}:
"""
    return f"""
push rbx
push rsi
push rdi
push r12
push r13
push r14
push r15
push rbp
sub rsp, 0x38
mov r12d, ecx
movzx r13d, dl
mov qword ptr [rsp + 0x20], 0
mov rbp, 0x7fffffffffffffff
mov rcx, qword ptr [rip + {disp}]
call {hex(GETINST)}
test rax, rax
jz done
mov rax, qword ptr [rax + 0x88]
test rax, rax
jz done
mov rsi, qword ptr [rax + 0x30]
test rsi, rsi
jz done
xor edi, edi
outer:
cmp edi, dword ptr [rsi + 0x18]
jge done
mov rbx, qword ptr [rsi + rdi*8 + 0x20]
inc edi
test rbx, rbx
jz outer
xor r14d, r14d
inner:
cmp r14d, dword ptr [rbx + 0x18]
jge outer
mov rcx, qword ptr [rbx + r14*8 + 0x20]
inc r14d
test rcx, rcx
jz inner
test r12d, r12d
jz sideok
cmp r12d, dword ptr [rcx + 0x14]
jne inner
sideok:
mov r15, rcx
xor edx, edx
call {hex(ISDEAD)}
test al, al
jnz inner
test r13b, r13b
jnz eligible
cmp byte ptr [r15 + 0xe8], 0
jne inner
eligible:
mov rcx, r15
xor edx, edx
xor r8d, r8d
call {hex(GETNOW)}
movsxd rax, eax
mov qword ptr [rsp + 0x28], rax
mov ecx, dword ptr [r15 + 0x10]
call {hex(DEF)}
movsxd rax, eax
imul rax, qword ptr [rsp + 0x28]
mov qword ptr [rsp + 0x28], rax
{res}
mov eax, dword ptr [rsp + 0x30]
cmp eax, 10
jge minok
mov eax, 10
minok:
movsxd rcx, eax
mov rax, qword ptr [rsp + 0x28]
imul rax, rax, 100
cqo
idiv rcx
mov qword ptr [rsp + 0x28], rax
mov rax, qword ptr [rsp + 0x28]
cmp rax, rbp
jge inner
mov rbp, rax
mov eax, dword ptr [r15 + 0x10]
mov qword ptr [rsp + 0x20], rax
jmp inner
done:
mov rax, qword ptr [rsp + 0x20]
add rsp, 0x38
pop rbp
pop r15
pop r14
pop r13
pop r12
pop rdi
pop rsi
pop rbx
ret
"""
def build():
    b0=asm(src(0),CAVE)
    i=b0.index(bytes([0x48,0x8b,0x0d])); disp=KLASS-(CAVE+i+7)
    b=asm(src(disp),CAVE); assert len(b)==len(b0); return b
if __name__=='__main__':
    b=build(); print(len(b)); open('cave3.bin','wb').write(b)
