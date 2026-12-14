mem[512] = 0
mem[513] = -65536
mem[514] = 65535
mem[515] = 0
mem[516] = -1

mem[700] = 600
mem[mem[700]] = sgn(mem[512])

mem[700] = 601
mem[mem[700]] = sgn(mem[513])

mem[700] = 602
mem[mem[700]] = sgn(mem[514])

mem[700] = 603
mem[mem[700]] = sgn(mem[515])

mem[700] = 604
mem[mem[700]] = sgn(mem[516])
