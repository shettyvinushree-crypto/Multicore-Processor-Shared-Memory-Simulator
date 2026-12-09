from dataclasses import dataclass
# Parameters

NUM_CORES=3
LANE_WIDTH_BITS=32
RATE=1
ARB_OVERHEAD=1

# Packet

@dataclass
class Packet:
    core_id:int
    kind:str
    address:int
    size_bytes:int
    arrival:int

def transfer_cycles(size_bytes):
        bytes_per_cycle=(LANE_WIDTH_BITS//8)*RATE
        return-(-size_bytes//bytes_per_cycle)

 # sample workload

workload=[
          Packet(0,"READ",0x00,16,0),
          Packet(0,"WRITE",0x10,16,4),
          Packet(0,"READ",0x20,8,8),

           Packet(1,"READ",0x40,16,0),
           Packet(1,"WRITE",0x50,8,2),
           Packet(1,"READ",0x60,16,6),

            Packet(2,"READ",0x80,32,0),
            Packet(2,"WRITE",0x90,8,5),
            Packet(2,"READ",0xA0,16,10),
          ]

#arbiters(pick the winner)
#rule 1:FCFS
def fcfs(ready):
      return min(ready,key=lambda p:p.arrival)

#rule 2:fixed priority
def fixed_priority(ready):
      return min(ready,key=lambda p:(p.core_id,p.arrival))

#rule 3:round_robin
last_served=-1
def round_robin(ready):
      global last_served
      for step in range(1,NUM_CORES+1):
            core=(last_served+step)%NUM_CORES
            candidates=[p for p in ready if p.core_id==core]
            if candidates:
                  last_served=core
                  return min(candidates,key=lambda p:p.arrival)

#simulator(runs the workload)

def simulate(workload,arbiter):
      pending=sorted(workload,key=lambda p:p.arrival)
      time=0
      result=[]
      while pending:
            ready=[p for p in pending if p.arrival <=time]
            if not ready:
                  time=min(p.arrival for p in pending)
                  continue
            chosen=arbiter(ready)
            pending.remove(chosen)
            start=time+ARB_OVERHEAD
            end=start+transfer_cycles(chosen.size_bytes)
            wait=start-chosen.arrival
            result.append((chosen,start,end,wait))
            time=end
      return result

#report (prints the schedule and throughput calculator)
def run(name,arbiter):
      global last_served
      last_served=-1
      results=simulate(workload,arbiter)

      print("===",name,"===")
      for p,start,end,wait in results:
            print(f"core{p.core_id} {p.kind:5} arrives {p.arrival:2}"
                  f"start {start:2} end {end:2} wait {wait:2}")

      total_cycles=results[-1][2]
      total_bytes=sum(p.size_bytes for p in workload)
      avg_wait=sum(r[3] for r in results)/len(results)

      print("total cycles:",total_cycles)
      print("throughput(bytes/cycle):",round(total_bytes/total_cycles,2))
      print("average wait:",round(avg_wait,2))
      for c in range (NUM_CORES):
                  waits=[r[3] for r in results if r[0].core_id==c]
                  print(f" core{c}average wait:",round(sum(waits)/len(waits),2))
                  print()

run("FCFS",fcfs)
run("fixed priority",fixed_priority)
run("round robin",round_robin)     

#test cases
def check(name,wl,arbiter,expected):
      global last_served
      last_served=-1
      results=simulate(wl,arbiter)
      got=[(r[0].core_id,r[1],r[2],r[3])for r in results]
      print(name,"PASS" if got == expected else "FAIL",got)

t1=[Packet(0,"READ",0x00,16,0),Packet(1,"READ",0x10,16,0)]
t2=[Packet(0,"READ",0x00,16,5)]
t3=[Packet(0,"READ",0x00,16,0),Packet(0,"WRITE",0x10,16,0),
      Packet(1,"READ",0x20,16,0)]
t4=[Packet(0,"READ",0x00,16,0),Packet(1,"READ",0x10,8,0)]
t5=[Packet(0,"READ",0x00,16,0),Packet(1,"READ",0x10,16,0),
    Packet(2,"READ",0x20,16,0)]

check("test 1 FCFS", t1, fcfs, [(0,1,5,1),(1,6,10,6)])
check("test 2 idle", t2, fcfs, [(0,6,10,1)])
check("test 3 priority", t3, fixed_priority, [(0,1,5,1),(0,6,10,6),(1,11,15,11)])
check("test 3 round robin", t3, round_robin, [(0,1,5,1),(1,6,10,6),(0,11,15,11)])
check("test 4 FCFS", t4, fcfs, [(0,1,5,1),(1,6,8,6)])
check("test 5 round robin 3 cores", t5, round_robin, [(0,1,5,1),(1,6,10,6),(2,11,15,11)])
print()


#gantt chart (who used the bus and when)
import matplotlib.pyplot as plt

def gantt(name,arbiter):
      global last_served
      last_served=-1
      results=simulate(workload,arbiter)
      colors=["tab:blue","tab:orange","tab:green"]

      fig,ax=plt.subplots(figsize=(10,3))
      for p, start,end,wait in results:
            ax.broken_barh([(start-ARB_OVERHEAD,ARB_OVERHEAD),(start,end-start)],(p.core_id-0.4,0.8),
                  facecolors=["lightgrey",colors[p.core_id%3]])
            ax.text(start+(end-start)/2,p.core_id,p.kind[0],
                  ha="center",va="center",color="red")

      ax.set_yticks(range(NUM_CORES))
      ax.set_yticklabels(["core"+str(c)for c in range(NUM_CORES)])
      ax.set_xlabel("cycle(grey=1-cycle arbitration overhead)")
      ax.set_title("bus usage-"+name)
      ax.grid(True,axis="x")
      plt.show() 

gantt("FCFS",fcfs)
gantt("fixed priority",fixed_priority)
gantt("round robin",round_robin)     

