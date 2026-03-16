#!/usr/bin/env python3
"""Assembly simulator — x86-like instruction set."""
import sys

class CPU:
    def __init__(self):
        self.regs={"eax":0,"ebx":0,"ecx":0,"edx":0,"esp":256,"ebp":0}
        self.flags={"ZF":0,"SF":0,"CF":0}; self.memory=[0]*512; self.ip=0
    def get(self,op):
        if op in self.regs: return self.regs[op]
        if op.lstrip('-').isdigit(): return int(op)
        return 0
    def set(self,dst,val):
        self.regs[dst]=val; self.flags["ZF"]=1 if val==0 else 0; self.flags["SF"]=1 if val<0 else 0
    def execute(self,program):
        lines=[l.strip().split(';')[0].strip() for l in program.strip().split('\n') if l.strip() and not l.strip().startswith(';')]
        labels={}
        for i,l in enumerate(lines):
            if l.endswith(':'): labels[l[:-1]]=i
        self.ip=0; steps=0
        while self.ip<len(lines) and steps<10000:
            line=lines[self.ip]; steps+=1
            if line.endswith(':'): self.ip+=1; continue
            parts=line.replace(',',' ').split(); op=parts[0].lower()
            if op=='mov': self.set(parts[1],self.get(parts[2]))
            elif op=='add': self.set(parts[1],self.get(parts[1])+self.get(parts[2]))
            elif op=='sub': self.set(parts[1],self.get(parts[1])-self.get(parts[2]))
            elif op=='mul': self.set("eax",self.get("eax")*self.get(parts[1]))
            elif op=='inc': self.set(parts[1],self.get(parts[1])+1)
            elif op=='dec': self.set(parts[1],self.get(parts[1])-1)
            elif op=='cmp': v=self.get(parts[1])-self.get(parts[2]); self.flags["ZF"]=1 if v==0 else 0; self.flags["SF"]=1 if v<0 else 0
            elif op=='jmp': self.ip=labels[parts[1]]; continue
            elif op=='je' and self.flags["ZF"]: self.ip=labels[parts[1]]; continue
            elif op=='jne' and not self.flags["ZF"]: self.ip=labels[parts[1]]; continue
            elif op=='jl' and self.flags["SF"]: self.ip=labels[parts[1]]; continue
            elif op=='jg' and not self.flags["SF"] and not self.flags["ZF"]: self.ip=labels[parts[1]]; continue
            elif op=='push': self.regs["esp"]-=1; self.memory[self.regs["esp"]]=self.get(parts[1])
            elif op=='pop': self.set(parts[1],self.memory[self.regs["esp"]]); self.regs["esp"]+=1
            elif op=='call': self.regs["esp"]-=1; self.memory[self.regs["esp"]]=self.ip+1; self.ip=labels[parts[1]]; continue
            elif op=='ret': self.ip=self.memory[self.regs["esp"]]; self.regs["esp"]+=1; continue
            elif op=='hlt': break
            self.ip+=1

if __name__ == "__main__":
    cpu=CPU()
    # Compute factorial of 5
    cpu.execute("""
        mov eax, 1
        mov ecx, 5
    loop:
        cmp ecx, 0
        je done
        mul ecx
        dec ecx
        jmp loop
    done:
        hlt
    """)
    print(f"  5! = {cpu.regs['eax']} (expected 120)")
    print(f"  Registers: {cpu.regs}")
