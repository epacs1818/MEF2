import numpy as np

with open("Input_Q4_160.txt", "r", encoding="utf-8") as arq:
    
    lin = arq.readline()#============================================================
    lin = arq.readline()#				tipo de elemento
    lin = arq.readline()#=== Quadrilateral (1) == Triangular(2) =====================
    
    lin = arq.readline().split()
    tipo_elemento = int(lin[0])
    
    lin = arq.readline()#============================================================
    lin = arq.readline()
    
    lin = arq.readline()#==== Número de pontos de integração ========================
    lin = arq.readline()#tipo de elemento:  			csi				eta
    lin = arq.readline()#	Quadrilateral(Gauss):  n_pont_int_csi	n_pont_int_eta
    lin = arq.readline()#	Triangular(Hammer):	   n_pont_int	
    lin = arq.readline()#-----------------------------------------------------------
    lin = arq.readline()#	Quadrilateral
    lin = arq.readline()#==== n_pont_int_csi === n_pont_int_eta ====================
    
    n_pont_int_csi = 0
    n_pont_int_eta = 0
    n_pont_int = 0

    if (tipo_elemento == 1): 
        lin = arq.readline().split()		
        n_pont_int_csi = int(lin[0])
        n_pont_int_eta= int(lin[1])
    
    lin = arq.readline()#===========================================================
    lin = arq.readline()#	Triangular
    lin = arq.readline()#==== n_pont_int ===========================================
    		
    if (tipo_elemento == 2): 
        lin = arq.readline().split()		
        n_pont_int = int(lin[0])
    else:
        n_pont_int = 0
	
    lin = arq.readline()#===========================================================
    lin = arq.readline() 
       
    lin = arq.readline()#===== DADOS GERAIS =========================================
    lin = arq.readline()#	nnos	nelems	n_nos_elem			tipo_EP 
    lin = arq.readline()#================================ (EPD = 0) == (EPT = 1)=====
    
    lin = arq.readline().split()
    nnos = int(lin[0])
    nelems = int(lin[1])
    n_nos_elem = int(lin[2])
    tipo_EP	= int(lin[3])
    print("nnos, nelems:", nnos, nelems)
    print("n_nos_elem, tipo_EP:", n_nos_elem, tipo_EP)
    
    lin = arq.readline()#=====================
    lin = arq.readline()#

    lin = arq.readline()#===== MATERIAIS ==========
    lin = arq.readline()#	nmats
    lin = arq.readline()#==========================
    
    lin = arq.readline().split()
    nmats = int(lin[0])
    
    lin = arq.readline()#==========================
    lin = arq.readline()#	mat		young       poisson
    lin = arq.readline()#==========================
    
    young = np.zeros(nmats, dtype = float)
    poisson = np.zeros(nmats, dtype = float)
    for i_mat in range(0,nmats):
        lin = arq.readline().split()
        young[int(lin[0])-1] = float(lin[1])
        poisson[int(lin[0])-1] = float(lin[2])
        
    lin = arq.readline()#==========================
    lin = arq.readline()#
    
    arq.readline()#== SECOES TRANSVERSAIS ===
    arq.readline()#	nsect
    arq.readline()#==========================
    
    lin = arq.readline().split()
    nsect = int(lin[0])
    
    arq.readline()#==========================
    arq.readline()#	secao		espessura
    arq.readline()#==========================
    
    esp = np.zeros((nsect), dtype = float)
    for i_sec in range(0,nsect):
        lin = arq.readline().split()
        sec= int(lin[0]) - 1
        esp[sec] = float(lin[1])
    print("esp: ", esp)
    
    arq.readline()#==========================
    arq.readline()#    
    

    arq.readline()#==== COORDENADAS =============================
    arq.readline()#	no	coord_x		coord_y
    arq.readline()#==============================================
    
    coord = np.zeros((nnos,2), dtype = float)
    for ino in range(0,nnos):
        lin = arq.readline().split()
        no = int(lin[0])
        coord[no-1,0] = float(lin[1])
        coord[no-1,1] = float(lin[2])
    print("coord: ", coord)
       
    arq.readline()#==============================================
    arq.readline()
    
    lin = arq.readline()#==== ELEMENTOS ===============================
    lin = arq.readline()#	elem	no1 .. n_nos_elem		material    secao
    lin = arq.readline()#==============================================
    
    inc = np.zeros((nelems,n_nos_elem), dtype = int)
    material = np.zeros(nelems, dtype = int)
    secao = np.zeros(nelems, dtype = int)
    for i_elems in range(0,nelems):
        lin = arq.readline().split()
        for i_n_nos_elem in range(0,n_nos_elem):
            inc[int(lin[0])-1,i_n_nos_elem] = int(lin[i_n_nos_elem+1])
        material[int(lin[0])-1] = int(lin[n_nos_elem+1])
        secao[int(lin[0])-1] = int(lin[n_nos_elem+2])
    print("inc: ", inc)
    print("material: ", material)
    print("secao: ", secao)
    
    lin = arq.readline()#==================================
    lin = arq.readline()#
    
    lin = arq.readline()#==== CARREGAMENTOS ===============
    lin = arq.readline()#	ncar
    lin = arq.readline()#==================================
    
    lin = arq.readline().split()#	3
    ncar = int(lin[0])
    
    lin = arq.readline()#==================================
    lin = arq.readline()#	no		dir		val
    lin = arq.readline()#==================================
    
    car = np.zeros(2*nnos, dtype = float)
    for i_car in range(0,ncar):
        lin = arq.readline().split()
        no = int(lin[0])
        dir = int(lin[1])
        gl = (2*(no-1)+dir) - 1
        car[gl] = float(lin[2])
    #print("car: ", car)
    
    lin = arq.readline()#==================================
    lin = arq.readline()#
    
    lin = arq.readline()#=== CONDIÇÕES DE CONTORNO ========
    lin = arq.readline()#	n_cond_cont
    lin = arq.readline()#==================================
    
    lin = arq.readline().split()#	2
    n_cond_cont = int(lin[0])
    
    lin = arq.readline()#==================================
    lin = arq.readline()#	no		dir		tipo    valor
    lin = arq.readline()#==================================
    
    tipo_cc = np.zeros((2*nnos), dtype = int)
    valor_cc = np.zeros((2*nnos), dtype = float)
    for i_cond_cont in range(0,n_cond_cont):
        lin = arq.readline().split()
        no = int(lin[0])
        dir = int(lin[1])
        gl = (2*(no-1)+dir) - 1
        tipo_cc[gl] = int(lin[2])
        valor_cc[gl] = float(lin[3])
    print("tipo_cc: ", tipo_cc)
    print("valor_cc: ", valor_cc)
    
    lin = arq.readline()#==================================
	
  
def matriz_constitutiva(tipo_EP, poisson, young):
    
    matriz_const = np.zeros((3,3), dtype = float)
    
    if (tipo_EP == 0): #Estado Plano de Deformação (EPD)
        nil = poisson / (1.0 - poisson)
        El = young / (1.0 - poisson*poisson)
    elif (tipo_EP == 1): #Estado Plano de Tensão (EPT)
        nil = poisson
        El = young
      
    matriz_const[0,0] = 1.0
    matriz_const[0,1] = nil
    matriz_const[1,0] = nil
    matriz_const[1,1] = 1.0 
    matriz_const[2,2] = (1.0 - nil) / 2.0
    
    matriz_const = matriz_const * (El / (1.0 - nil*nil))
    
    return matriz_const
matriz_const = matriz_constitutiva(tipo_EP, poisson[0], young[0])
print("matriz_const: ", matriz_const)


def funcoes_forma(tipo_elemento, n_nos_elem, csi, eta):
    
    if (tipo_elemento == 1): #quadrilateral
        if (n_nos_elem == 4): # aproximação linear
            fi = np.zeros((n_nos_elem), dtype = float)
            fi[0] = 1.0 / 4.0 * (1.0 - csi) * (1.0 - eta) 
            fi[1] = 1.0 / 4.0 * (1.0 + csi) * (1.0 - eta)
            fi[2] = 1.0 / 4.0 * (1.0 - csi) * (1.0 + eta)
            fi[3] = 1.0 / 4.0 * (1.0 + csi) * (1.0 + eta)
        elif (n_nos_elem == 8): # aproximação quadrática
            fi = np.zeros((n_nos_elem), dtype = float)
            fi[0] = 1.0 / 4.0 * (1.0 - csi) * (1.0 - eta) * (-csi - eta - 1.0)
            fi[1] = 1.0 / 4.0 * (1.0 + csi) * (1.0 - eta) * ( csi - eta - 1.0)
            fi[2] = 1.0 / 4.0 * (1.0 - csi) * (1.0 + eta) * (-csi + eta - 1.0)
            fi[3] = 1.0 / 4.0 * (1.0 + csi) * (1.0 + eta) * ( csi + eta - 1.0)
            fi[4] = 1.0 / 2.0 * (1.0 - csi*csi) * (1.0 - eta)
            fi[5] = 1.0 / 2.0 * (1.0 + csi) * (1.0 - eta*eta)
            fi[6] = 1.0 / 2.0 * (1.0 - csi*csi) * (1.0 + eta)
            fi[7] = 1.0 / 2.0 * (1.0 - csi) * (1.0 - eta*eta)
        elif (n_nos_elem == 9): # aproximação quadrática
            fi = np.zeros((n_nos_elem), dtype = float)
            fi[0] = 1.0 / 4.0 * csi * eta * (csi - 1.0) * (eta - 1.0)
            fi[1] = 1.0 / 4.0 * csi * eta * (csi + 1.0) * (eta - 1.0)
            fi[2] = 1.0 / 4.0 * csi * eta * (csi - 1.0) * (eta + 1.0)
            fi[3] = 1.0 / 4.0 * csi * eta * (csi + 1.0) * (eta + 1.0)
            fi[4] = 1.0 / 2.0 * (1.0 - csi*csi) * eta * (eta - 1.0)
            fi[5] = 1.0 / 2.0 * csi * (csi + 1.0) * (1.0 - eta*eta)
            fi[6] = 1.0 / 2.0 * (1.0 - csi*csi) * eta * (eta + 1.0)
            fi[7] = 1.0 / 2.0 * csi * (csi - 1.0) * (1.0 - eta*eta)
            fi[8] = (1.0 - csi*csi) * (1.0 - eta*eta)
        
    elif (tipo_elemento == 2): #triangular
        if (n_nos_elem == 3): # aproximação linear
            fi = np.zeros((n_nos_elem), dtype = float)
            fi[0] = 1.0 - csi - eta
            fi[1] = csi
            fi[2] = eta
        elif (n_nos_elem == 6): # aproximação quadrática
            fi = np.zeros((n_nos_elem), dtype = float)
            L1 = 1.0 - csi - eta
            L2 = csi
            L3 = eta
            fi[0] = L1 * (2.0*L1 - 1.0)
            fi[1] = L2 * (2.0*L2 - 1.0)
            fi[2] = L3 * (2.0*L3 - 1.0)
            fi[3] = 4.0 * L1 * L2
            fi[4] = 4.0 * L2 * L3
            fi[5] = 4.0 * L1 * L3
        elif (n_nos_elem == 10): # aproximação cúbica
            fi = np.zeros((n_nos_elem), dtype = float)
            L1 = 1.0 - csi - eta
            L2 = csi
            L3 = eta
            fi[0] = 1.0 / 2.0 * L1 * (3.0*L1 - 1.0) * (3.0*L1 - 2.0)
            fi[1] = 1.0 / 2.0 * L2 * (3.0*L2 - 1.0) * (3.0*L2 - 2.0)
            fi[2] = 1.0 / 2.0 * L3 * (3.0*L3 - 1.0) * (3.0*L3 - 2.0)
            fi[3] = 9.0 / 2.0 * L1 * L2 * (3.0*L1 - 1.0)
            fi[4] = 9.0 / 2.0 * L1 * L2 * (3.0*L2 - 1.0)
            fi[5] = 9.0 / 2.0 * L2 * L3 * (3.0*L2 - 1.0)
            fi[6] = 9.0 / 2.0 * L2 * L3 * (3.0*L3 - 1.0)
            fi[7] = 9.0 / 2.0 * L1 * L3 * (3.0*L3 - 1.0)
            fi[8] = 9.0 / 2.0 * L1 * L3 * (3.0*L1 - 1.0)
            fi[9] = 27.0 * L1 * L2 * L3
        
    return fi


def der_funcoes_forma(tipo_elemento, n_nos_elem, csi, eta):
    
    if (tipo_elemento == 1): # quadrilateral
        if (n_nos_elem == 4): # aproximação linear
            dfi = np.zeros((n_nos_elem,2), dtype = float)
            dfi[0,0] = -1.0 / 4.0 * (1.0 - eta); dfi[0,1] = -1.0 / 4.0 * (1.0 - csi)  
            dfi[1,0] =  1.0 / 4.0 * (1.0 - eta); dfi[1,1] = -1.0 / 4.0 * (1.0 + csi) 
            dfi[2,0] = -1.0 / 4.0 * (1.0 + eta); dfi[2,1] =  1.0 / 4.0 * (1.0 - csi) 
            dfi[3,0] =  1.0 / 4.0 * (1.0 + eta); dfi[3,1] =  1.0 / 4.0 * (1.0 + csi) 
            
        elif (n_nos_elem == 8): # aproximação quadrática
            dfi = np.zeros((n_nos_elem,2), dtype = float)
            dfi[0,0] =  1.0 / 4.0 * (1.0 - eta) * ( 2.0*csi + eta); dfi[0,1] =  1.0 / 4.0 * (1.0 - csi) * ( csi + 2.0*eta)
            dfi[1,0] =  1.0 / 4.0 * (1.0 - eta) * ( 2.0*csi - eta); dfi[1,1] =  1.0 / 4.0 * (1.0 + csi) * (-csi + 2.0*eta)
            dfi[2,0] =  1.0 / 4.0 * (1.0 + eta) * ( 2.0*csi - eta); dfi[2,1] =  1.0 / 4.0 * (1.0 - csi) * (-csi + 2.0*eta)
            dfi[3,0] =  1.0 / 4.0 * (1.0 + eta) * ( 2.0*csi + eta); dfi[3,1] =  1.0 / 4.0 * (1.0 + csi) * ( csi + 2.0*eta)
            dfi[4,0] = -csi * (1.0 - eta);                          dfi[4,1] = -1.0 / 2.0 * (1.0 - csi*csi)
            dfi[5,0] =  1.0 / 2.0 * (1.0 - eta*eta);                dfi[5,1] = -eta * (1.0 + csi)
            dfi[6,0] = -csi * (1.0 + eta);                          dfi[6,1] =  1.0 / 2.0 * (1.0 - csi*csi)
            dfi[7,0] = -1.0 / 2.0 * (1.0 - eta*eta);                dfi[7,1] = -eta * (1.0 - csi)
        elif (n_nos_elem == 9): # aproximação quadrática
            dfi = np.zeros((n_nos_elem,2), dtype = float)
            dfi[0,0] =  1.0 / 4.0 * (2.0*csi - 1.0) * eta * (eta - 1.0); dfi[0,1] =  1.0 / 4.0 * csi * (csi - 1.0) * (2.0*eta - 1.0)
            dfi[1,0] =  1.0 / 4.0 * (2.0*csi + 1.0) * eta * (eta - 1.0); dfi[1,1] =  1.0 / 4.0 * csi * (csi + 1.0) * (2.0*eta - 1.0)
            dfi[2,0] =  1.0 / 4.0 * (2.0*csi - 1.0) * eta * (eta + 1.0); dfi[2,1] =  1.0 / 4.0 * csi * (csi - 1.0) * (2.0*eta + 1.0)
            dfi[3,0] =  1.0 / 4.0 * (2.0*csi + 1.0) * eta * (eta + 1.0); dfi[3,1] =  1.0 / 4.0 * csi * (csi + 1.0) * (2.0*eta + 1.0)
            dfi[4,0] = -csi * eta * (eta - 1.0);                         dfi[4,1] =  1.0 / 2.0 * (1.0 - csi*csi) * (2.0*eta - 1.0)
            dfi[5,0] =  1.0 / 2.0 * (2.0*csi + 1.0) * (1.0 - eta*eta);   dfi[5,1] = -csi * (csi + 1.0) * eta
            dfi[6,0] = -csi * eta * (eta + 1.0);                         dfi[6,1] =  1.0 / 2.0 * (1.0 - csi*csi) * (2.0*eta + 1.0)
            dfi[7,0] =  1.0 / 2.0 * (2.0*csi - 1.0) * (1.0 - eta*eta);   dfi[7,1] = -csi * (csi - 1.0) * eta
            dfi[8,0] = -2.0 * csi * (1.0 - eta*eta);                     dfi[8,1] = -2.0 * eta * (1.0 - csi*csi)
        
    elif (tipo_elemento == 2): # triangular
        if (n_nos_elem == 3): # aproximação linear
            dfi = np.zeros((n_nos_elem,2), dtype = float)
            dfi[0,0] = -1.0; dfi[0,1] = -1.0
            dfi[1,0] =  1.0; dfi[1,1] =  0.0
            dfi[2,0] =  0.0; dfi[2,1] =  1.0
            
        elif (n_nos_elem == 6): # aproximação quadrática
            dfi = np.zeros((n_nos_elem,2), dtype = float)
            L1 = 1.0 - csi - eta
            L2 = csi
            L3 = eta
            dfi[0,0] = 1.0 - 4.0*L1;  dfi[0,1] = 1.0 - 4.0*L1
            dfi[1,0] = 4.0*L2 - 1.0;  dfi[1,1] = 0.0
            dfi[2,0] = 0.0;           dfi[2,1] = 4.0*L3 - 1.0
            dfi[3,0] = 4.0*(L1 - L2); dfi[3,1] = -4.0*L2
            dfi[4,0] = 4.0*L3;        dfi[4,1] = 4.0*L2
            dfi[5,0] = -4.0*L3;       dfi[5,1] = 4.0*(L1 - L3)
        elif (n_nos_elem == 10): # aproximação cúbica
            dfi = np.zeros((n_nos_elem,2), dtype = float)
            L1 = 1.0 - csi - eta
            L2 = csi
            L3 = eta
            dfi[0,0] = -1.0/2.0*(27.0*L1*L1 - 18.0*L1 + 2.0)
            dfi[0,1] = -1.0/2.0*(27.0*L1*L1 - 18.0*L1 + 2.0)
            dfi[1,0] =  1.0/2.0*(27.0*L2*L2 - 18.0*L2 + 2.0)
            dfi[1,1] =  0.0
            dfi[2,0] =  0.0
            dfi[2,1] =  1.0/2.0*(27.0*L3*L3 - 18.0*L3 + 2.0)
            dfi[3,0] =  9.0/2.0*(L1*(3.0*L1 - 1.0) - L2*(6.0*L1 - 1.0))
            dfi[3,1] = -9.0/2.0*L2*(6.0*L1 - 1.0)
            dfi[4,0] =  9.0/2.0*(L1*(6.0*L2 - 1.0) - L2*(3.0*L2 - 1.0))
            dfi[4,1] = -9.0/2.0*L2*(3.0*L2 - 1.0)
            dfi[5,0] =  9.0/2.0*L3*(6.0*L2 - 1.0)
            dfi[5,1] =  9.0/2.0*L2*(3.0*L2 - 1.0)
            dfi[6,0] =  9.0/2.0*L3*(3.0*L3 - 1.0)
            dfi[6,1] =  9.0/2.0*L2*(6.0*L3 - 1.0)
            dfi[7,0] = -9.0/2.0*L3*(3.0*L3 - 1.0)
            dfi[7,1] =  9.0/2.0*(L1*(6.0*L3 - 1.0) - L3*(3.0*L3 - 1.0))
            dfi[8,0] = -9.0/2.0*L3*(6.0*L1 - 1.0)
            dfi[8,1] =  9.0/2.0*(L1*(3.0*L1 - 1.0) - L3*(6.0*L1 - 1.0))
            dfi[9,0] =  27.0*L3*(L1 - L2)
            dfi[9,1] =  27.0*L2*(L1 - L3)
        
    return dfi
 
 
def pontos_integracao(tipo_elemento,n_pontos_int):
    
    if (tipo_elemento == 1): # Quadratura de Gauss (quadrilaterais)
        if (n_pontos_int == 1):
            coord_pont_int = np.zeros((1), dtype =float)
            w_coord_pont_int = np.zeros((1), dtype =float)
            coord_pont_int[0] = 0.0; w_coord_pont_int[0] = 2.0
            
        elif (n_pontos_int == 2):
            coord_pont_int = np.zeros((2), dtype =float)
            w_coord_pont_int = np.zeros((2), dtype =float)
            coord_pont_int[0] = -1.0 / np.sqrt(3.0); w_coord_pont_int[0] = 1.0
            coord_pont_int[1] =  1.0 / np.sqrt(3.0); w_coord_pont_int[1] = 1.0
            
        elif (n_pontos_int == 3):
            coord_pont_int = np.zeros((3), dtype =float)
            w_coord_pont_int = np.zeros((3), dtype =float)
            coord_pont_int[0] = -np.sqrt(3.0 / 5.0); w_coord_pont_int[0] = 5.0 / 9.0
            coord_pont_int[1] =  0.0;                w_coord_pont_int[1] = 8.0 / 9.0
            coord_pont_int[2] =  np.sqrt(3.0 / 5.0); w_coord_pont_int[2] = 5.0 / 9.0
            
        elif (n_pontos_int == 4):
            coord_pont_int = np.zeros((4), dtype =float)
            w_coord_pont_int = np.zeros((4), dtype =float)
            coord_pont_int[0] = -np.sqrt((3.0 + 2.0 * np.sqrt(6.0 / 5.0)) / 7.0)
            coord_pont_int[1] = -np.sqrt((3.0 - 2.0 * np.sqrt(6.0 / 5.0)) / 7.0)
            coord_pont_int[2] =  np.sqrt((3.0 - 2.0 * np.sqrt(6.0 / 5.0)) / 7.0)
            coord_pont_int[3] =  np.sqrt((3.0 + 2.0 * np.sqrt(6.0 / 5.0)) / 7.0)
            w_coord_pont_int[0] = (18.0 - np.sqrt(30.0)) / 36.0
            w_coord_pont_int[1] = (18.0 + np.sqrt(30.0)) / 36.0
            w_coord_pont_int[2] = (18.0 + np.sqrt(30.0)) / 36.0
            w_coord_pont_int[3] = (18.0 - np.sqrt(30.0)) / 36.0
        
    elif (tipo_elemento == 2): # Quadratura de Hammer (triangulares)
        if (n_pontos_int == 1):
            coord_pont_int = np.zeros((1,2), dtype =float)
            w_coord_pont_int = np.zeros((1), dtype =float)
            coord_pont_int[0,0] = 1.0 / 3.0; coord_pont_int[0,1] = 1.0 / 3.0
            w_coord_pont_int[0] = 1.0 / 2.0
            
        elif (n_pontos_int == 3):
            coord_pont_int = np.zeros((3,2), dtype =float)
            w_coord_pont_int = np.zeros((3), dtype =float)
            coord_pont_int[0,0] = 1.0 / 6.0; coord_pont_int[0,1] = 1.0 / 6.0
            coord_pont_int[1,0] = 2.0 / 3.0; coord_pont_int[1,1] = 1.0 / 6.0
            coord_pont_int[2,0] = 1.0 / 6.0; coord_pont_int[2,1] = 2.0 / 3.0
            w_coord_pont_int[0] = 1.0 / 6.0
            w_coord_pont_int[1] = 1.0 / 6.0
            w_coord_pont_int[2] = 1.0 / 6.0
            
        elif (n_pontos_int == 4):
            coord_pont_int = np.zeros((4,2), dtype =float)
            w_coord_pont_int = np.zeros((4), dtype =float)
            coord_pont_int[0,0] = 1.0 / 3.0; coord_pont_int[0,1] = 1.0 / 3.0
            w_coord_pont_int[0] = -27.0 / 96.0
            coord_pont_int[1,0] = 3.0 / 5.0; coord_pont_int[1,1] = 1.0 / 5.0
            coord_pont_int[2,0] = 1.0 / 5.0; coord_pont_int[2,1] = 3.0 / 5.0
            coord_pont_int[3,0] = 1.0 / 5.0; coord_pont_int[3,1] = 1.0 / 5.0
            w_coord_pont_int[1] = 25.0 / 96.0
            w_coord_pont_int[2] = 25.0 / 96.0
            w_coord_pont_int[3] = 25.0 / 96.0
            
        elif (n_pontos_int == 6):
            a = 0.816847572980459; b = 0.091576213509771; w1 = 0.054975871827661
            c = 0.108103018168070; d = 0.445948490915965; w2 = 0.111690794839005
            coord_pont_int = np.zeros((6,2), dtype =float)
            w_coord_pont_int = np.zeros((6), dtype =float)
            coord_pont_int[0,0] = b; coord_pont_int[0,1] = a; w_coord_pont_int[0] = w1
            coord_pont_int[1,0] = a; coord_pont_int[1,1] = b; w_coord_pont_int[1] = w1
            coord_pont_int[2,0] = b; coord_pont_int[2,1] = b; w_coord_pont_int[2] = w1
            coord_pont_int[3,0] = d; coord_pont_int[3,1] = c; w_coord_pont_int[3] = w2
            coord_pont_int[4,0] = c; coord_pont_int[4,1] = d; w_coord_pont_int[4] = w2
            coord_pont_int[5,0] = d; coord_pont_int[5,1] = d; w_coord_pont_int[5] = w2
            
        elif (n_pontos_int == 7):
            a = 0.059715871789770; b = 0.470142064105115; w1 = 0.066197076394253
            c = 0.797426985353087; d = 0.101286507323456; w2 = 0.062969590272414
            coord_pont_int = np.zeros((7,2), dtype =float)
            w_coord_pont_int = np.zeros((7), dtype =float)
            coord_pont_int[0,0] = 1.0 / 3.0; coord_pont_int[0,1] = 1.0 / 3.0
            w_coord_pont_int[0] = 0.1125
            coord_pont_int[1,0] = a; coord_pont_int[1,1] = b; w_coord_pont_int[1] = w1
            coord_pont_int[2,0] = b; coord_pont_int[2,1] = a; w_coord_pont_int[2] = w1
            coord_pont_int[3,0] = b; coord_pont_int[3,1] = b; w_coord_pont_int[3] = w1
            coord_pont_int[4,0] = d; coord_pont_int[4,1] = c; w_coord_pont_int[4] = w2
            coord_pont_int[5,0] = c; coord_pont_int[5,1] = d; w_coord_pont_int[5] = w2
            coord_pont_int[6,0] = d; coord_pont_int[6,1] = d; w_coord_pont_int[6] = w2
    
    return coord_pont_int, w_coord_pont_int
 

def conectividade(nelems, n_nos_elem, inc):
    # Calcula a matriz de conectividade
    # var:
    #       conec
    # tamanho:
    #       [n_elems,n_gl_elem]
    
    conec = np.zeros((nelems,2*n_nos_elem), dtype = int)
    for i_elem in range(0,nelems):
        for i_no in range(0,n_nos_elem):
            for i_dir in range(0,2):
                conec[i_elem,2*i_no+i_dir] = 2 * (inc[i_elem,i_no] - 1) + (i_dir + 1)
    
    return conec
conec = conectividade(nelems, n_nos_elem, inc)
print("conec: ", conec)


def matriz_rigidez_elemento(tipo_elemento, tipo_EP,
                            i_elem, poisson, young,
                            esp,
                            n_pont_int_csi, n_pont_int_eta, n_pont_int):
        
    # matriz constitutiva do elemento
    mat_D = matriz_constitutiva(tipo_EP, poisson, young)
    
    # coordenadas dos nós do elemento
    x = np.zeros((n_nos_elem), dtype = float)
    y = np.zeros((n_nos_elem), dtype = float)
    for i_no in range(0,n_nos_elem):    
        x[i_no] = coord[inc[i_elem,i_no] - 1,0]
        y[i_no] = coord[inc[i_elem,i_no] - 1,1]
    
    if (tipo_elemento == 1): # quadrilateral
    
        # coordenada e peso dos pontos de integração
        coord_pont_int_csi, w_coord_pont_int_csi = pontos_integracao(tipo_elemento,n_pont_int_csi)
        coord_pont_int_eta, w_coord_pont_int_eta = pontos_integracao(tipo_elemento,n_pont_int_eta)
        
        # matriz de rigidez do elemento
        kelem = np.zeros((2*n_nos_elem,2*n_nos_elem), dtype = float)
        for i_ponto_int in range(0,n_pont_int_csi):
            for j_ponto_int in range(0,n_pont_int_eta):
                
                # coordenadas do ponto de integração
                csi = coord_pont_int_csi[i_ponto_int]
                eta = coord_pont_int_eta[j_ponto_int]
                
                # pedos do ponto de integração
                w_i = w_coord_pont_int_csi[i_ponto_int]
                w_j = w_coord_pont_int_eta[j_ponto_int]
                
                # derivada das funções de forma
                dfi = der_funcoes_forma(tipo_elemento, n_nos_elem, csi, eta)
                dN_dcsi = dfi[:,0]
                dN_deta = dfi[:,1]
                
                # matriz jacobiana
                mat_J = np.zeros((2,2), dtype = float)
                for i_no in range(0,n_nos_elem):
                    mat_J[0,0] += dN_dcsi[i_no] * x[i_no]
                    mat_J[0,1] += dN_dcsi[i_no] * y[i_no]
                    mat_J[1,0] += dN_deta[i_no] * x[i_no]
                    mat_J[1,1] += dN_deta[i_no] * y[i_no]
                
                # determinante da matriz jacobiana
                det_J = np.linalg.det(mat_J)
                
                # inversa da matriz jacobiana
                inv_mat_J = np.zeros((2,2), dtype = float)
                inv_mat_J = np.linalg.inv(mat_J)
                
                # matriz de relações cinemáticas
                mat_B = np.zeros((3,2*n_nos_elem), dtype = float)
                for i_no in range(0,n_nos_elem):
                    mat_B[0,2*i_no]     = dN_dcsi[i_no]*inv_mat_J[0,0] + dN_deta[i_no]*inv_mat_J[0,1] 
                    mat_B[1,2*i_no + 1] = dN_dcsi[i_no]*inv_mat_J[1,0] + dN_deta[i_no]*inv_mat_J[1,1]
                    mat_B[2,2*i_no]     = dN_dcsi[i_no]*inv_mat_J[1,0] + dN_deta[i_no]*inv_mat_J[1,1]
                    mat_B[2,2*i_no + 1] = dN_dcsi[i_no]*inv_mat_J[0,0] + dN_deta[i_no]*inv_mat_J[0,1] 
                
                # matriz de rigidez do elemento
                kelem += np.dot(np.transpose(mat_B),np.dot(mat_D,mat_B)) * det_J * w_i * w_j * esp
    
    elif (tipo_elemento == 2): # triangular
        
        # coordenada e peso dos pontos de integração
        coord_pont_int, w_coord_pont_int = pontos_integracao(tipo_elemento,n_pont_int)
        
        # matriz de rigidez do elemento
        kelem = np.zeros((2*n_nos_elem,2*n_nos_elem), dtype = float)
        for i_ponto_int in range(0,n_pont_int):
            
            # coordenadas do ponto de integração
            csi = coord_pont_int[i_ponto_int,0]
            eta = coord_pont_int[i_ponto_int,1]
            
            # peso do ponto de integração
            w_i = w_coord_pont_int[i_ponto_int]
            
            # derivada das funções de forma
            dfi = der_funcoes_forma(tipo_elemento, n_nos_elem, csi, eta)
            dN_dcsi = dfi[:,0]
            dN_deta = dfi[:,1]
            
            # matriz jacobiana
            mat_J = np.zeros((2,2), dtype = float)
            for i_no in range(0,n_nos_elem):
                mat_J[0,0] += dN_dcsi[i_no] * x[i_no]
                mat_J[0,1] += dN_dcsi[i_no] * y[i_no]
                mat_J[1,0] += dN_deta[i_no] * x[i_no]
                mat_J[1,1] += dN_deta[i_no] * y[i_no]
            
            # determinante da matriz jacobiana
            det_J = np.linalg.det(mat_J)
            
            # inversa da matriz jacobiana
            inv_mat_J = np.zeros((2,2), dtype = float)
            inv_mat_J = np.linalg.inv(mat_J)
            
            # matriz de relações cinemáticas
            mat_B = np.zeros((3,2*n_nos_elem), dtype = float)
            for i_no in range(0,n_nos_elem):
                mat_B[0,2*i_no]     = dN_dcsi[i_no]*inv_mat_J[0,0] + dN_deta[i_no]*inv_mat_J[0,1] 
                mat_B[1,2*i_no + 1] = dN_dcsi[i_no]*inv_mat_J[1,0] + dN_deta[i_no]*inv_mat_J[1,1]
                mat_B[2,2*i_no]     = dN_dcsi[i_no]*inv_mat_J[1,0] + dN_deta[i_no]*inv_mat_J[1,1]
                mat_B[2,2*i_no + 1] = dN_dcsi[i_no]*inv_mat_J[0,0] + dN_deta[i_no]*inv_mat_J[0,1] 
            
            # matriz de rigidez do elemento
            kelem += np.dot(np.transpose(mat_B),np.dot(mat_D,mat_B)) * det_J * w_i * esp
    
    return kelem


def matriz_rigidez_estrutura(n_nos, n_elems, material, secao, esp, 
                             conec, n_nos_elem, tipo_EP, tipo_elemento,
                             n_pont_int_csi, n_pont_int_eta,n_pont_int):
    #============================================================
    #   Montagem da matriz de rigidez
    #============================================================
    ngl = 2 * n_nos
    k_estr = np.zeros((ngl,ngl), dtype = float)
    gl_elem = 2 * n_nos_elem
    for i_elem in range(0,n_elems):
        
        i_mat = material[i_elem] - 1
        i_sec = secao[i_elem] - 1
        
        #Matriz de rigidez do elemento no sistema local
        k_elem_local =  matriz_rigidez_elemento(tipo_elemento, 
                                                tipo_EP,
                                                i_elem, 
                                                poisson[i_mat], 
                                                young[i_mat],
                                                esp[i_sec],
                                                n_pont_int_csi, 
                                                n_pont_int_eta,
                                                n_pont_int)
        
        #Montagem da matriz de rigidez da estrutura
        for i_gl in range(0,gl_elem):
            for j_gl in range(0,gl_elem):
                k_estr[conec[i_elem,i_gl]-1,conec[i_elem,j_gl]-1] += k_elem_local[i_gl,j_gl]
                
    return k_estr
k_estr = matriz_rigidez_estrutura(nnos, nelems, material, secao, esp, 
                                  conec, n_nos_elem, tipo_EP, tipo_elemento,  
                                  n_pont_int_csi, n_pont_int_eta,n_pont_int)
#print("kestr: ", k_estr)        


def vetor_forca_estrutura(nnos,car):
    # Cacula o vetor de forças da estrutura
    ngl = 2 * nnos
    f_estr = np.zeros((ngl), dtype = float)
    f_estr = car.copy()

    return f_estr
f_estr = vetor_forca_estrutura(nnos,car)
print("f_estr: ", f_estr)


def condicoes_contorno(nnos, k_estr, f_estr, tipo_cc, valor_cc):
    #============================================================
    #   Aplicação das condições de contorno
    #============================================================
    ngl = 2 * nnos
    k_estr_cc = k_estr.copy()
    f_estr_cc = f_estr.copy()
    for ilin in range(0,ngl):
        if (tipo_cc[ilin] == 1):
            for icol in range(0,ngl):
                f_estr_cc[icol] -= k_estr[icol,ilin]*valor_cc[ilin]
                
    for ilin in range(0,ngl):
        if (tipo_cc[ilin] == 1):              
            for icol in range(0,ngl): 
                k_estr_cc[ilin,icol] = 0.0
                k_estr_cc[icol,ilin] = 0.0
            k_estr_cc[ilin,ilin] = 1.0
            f_estr_cc[ilin] = valor_cc[ilin]
    #============================================================   
    
    return k_estr_cc, f_estr_cc
k_estr_cc, f_estr_cc = condicoes_contorno(nnos, k_estr, f_estr, tipo_cc, valor_cc)
#print("k_estr_cc: ", k_estr_cc)
#print("f_estr_cc: ", f_estr_cc)
  
  
#Calculo dos deslocamentos
desl = np.linalg.solve(k_estr_cc,f_estr_cc)
print("desl: ",desl) 


#Calculo das reações
reacoes = np.zeros((2*nnos), dtype = float)
reacoes = np.dot(k_estr,desl) - f_estr
print("reacoes: ", reacoes)   


def coord_adimensionais_nos_elementos(tipo_elemento, n_nos_elem):
    
    if (tipo_elemento == 1): # quadrilateral
        if (n_nos_elem == 4):
            coord_adim = np.zeros((n_nos_elem,2), dtype = float)
            coord_adim[0,0] = -1.0; coord_adim[0,1] = -1.0
            coord_adim[1,0] =  1.0; coord_adim[1,1] = -1.0
            coord_adim[2,0] = -1.0; coord_adim[2,1] =  1.0
            coord_adim[3,0] =  1.0; coord_adim[3,1] =  1.0 
        elif (n_nos_elem == 8):
            coord_adim = np.zeros((n_nos_elem,2), dtype = float)
            coord_adim[0,0] = -1.0; coord_adim[0,1] = -1.0
            coord_adim[1,0] =  1.0; coord_adim[1,1] = -1.0
            coord_adim[2,0] = -1.0; coord_adim[2,1] =  1.0
            coord_adim[3,0] =  1.0; coord_adim[3,1] =  1.0
            coord_adim[4,0] =  0.0; coord_adim[4,1] = -1.0
            coord_adim[5,0] =  1.0; coord_adim[5,1] =  0.0
            coord_adim[6,0] =  0.0; coord_adim[6,1] =  1.0
            coord_adim[7,0] = -1.0; coord_adim[7,1] =  0.0
        elif (n_nos_elem == 9):
            coord_adim = np.zeros((n_nos_elem,2), dtype = float)
            coord_adim[0,0] = -1.0; coord_adim[0,1] = -1.0
            coord_adim[1,0] =  1.0; coord_adim[1,1] = -1.0
            coord_adim[2,0] = -1.0; coord_adim[2,1] =  1.0
            coord_adim[3,0] =  1.0; coord_adim[3,1] =  1.0
            coord_adim[4,0] =  0.0; coord_adim[4,1] = -1.0
            coord_adim[5,0] =  1.0; coord_adim[5,1] =  0.0
            coord_adim[6,0] =  0.0; coord_adim[6,1] =  1.0
            coord_adim[7,0] = -1.0; coord_adim[7,1] =  0.0
            coord_adim[8,0] =  0.0; coord_adim[8,1] =  0.0
    elif (tipo_elemento == 2): # triangulares
        if (n_nos_elem == 3):
            coord_adim = np.zeros((n_nos_elem,2), dtype = float)
            coord_adim[0,0] = 0.0; coord_adim[0,1] = 0.0
            coord_adim[1,0] = 1.0; coord_adim[1,1] = 0.0
            coord_adim[2,0] = 0.0; coord_adim[2,1] = 1.0
        elif (n_nos_elem == 6):
            coord_adim = np.zeros((n_nos_elem,2), dtype = float)
            coord_adim[0,0] = 0.0; coord_adim[0,1] = 0.0
            coord_adim[1,0] = 1.0; coord_adim[1,1] = 0.0
            coord_adim[2,0] = 0.0; coord_adim[2,1] = 1.0
            coord_adim[3,0] = 1.0 / 2.0; coord_adim[3,1] = 0.0
            coord_adim[4,0] = 1.0 / 2.0; coord_adim[4,1] = 1.0 / 2.0
            coord_adim[5,0] = 0.0; coord_adim[5,1] = 1.0 / 2.0
        elif (n_nos_elem == 10):
            coord_adim = np.zeros((n_nos_elem,2), dtype = float)
            coord_adim[0,0] = 0.0; coord_adim[0,1] = 0.0
            coord_adim[1,0] = 1.0; coord_adim[1,1] = 0.0
            coord_adim[2,0] = 0.0; coord_adim[2,1] = 1.0
            coord_adim[3,0] = 1.0 / 3.0; coord_adim[3,1] = 0.0
            coord_adim[4,0] = 2.0 / 3.0; coord_adim[4,1] = 0.0
            coord_adim[5,0] = 2.0 / 3.0; coord_adim[5,1] = 1.0 / 3.0
            coord_adim[6,0] = 1.0 / 3.0; coord_adim[6,1] = 2.0 / 3.0
            coord_adim[7,0] = 0.0; coord_adim[7,1] = 2.0 / 3.0
            coord_adim[8,0] = 0.0; coord_adim[8,1] = 1.0 / 3.0
            coord_adim[9,0] = 1.0 / 3.0; coord_adim[9,1] = 1.0 / 3.0
    
    return coord_adim


def PosProcessamento(n_nos, n_elems, tipo_elemento,
                     n_nos_elem, tipo_EP, conec, desl,
                     coord, inc, material, poisson, young):

    # Declara o vetor de deformações globais (número de nós)
    eps_x = np.zeros((n_nos), dtype = float)
    eps_y = np.zeros((n_nos), dtype = float)
    gama_xy = np.zeros((n_nos), dtype = float) 
    
    # Declara o vetor de tensões globais (número de nós)
    sig_x = np.zeros((n_nos), dtype = float)
    sig_y = np.zeros((n_nos), dtype = float)
    tal_xy = np.zeros((n_nos), dtype = float)  
    
    # Declara o vetor auxiliar para contabilizar quantos elementos pertencem ao mesmo nó
    v_count = np.zeros((n_nos), dtype = float) 
    
    # Define as coordenadas adimensionais do nós do elemento
    coord_adim = coord_adimensionais_nos_elementos(tipo_elemento, n_nos_elem)

    for i_elem in range(0,n_elems):
        
        # Deslocamentos dos graus de liberdade dos nós do elemento
        d_e = np.zeros((2*n_nos_elem), dtype = float)
        for i_no in range(0,n_nos_elem):
            for i_dir in range(0,2):
                i_gl = 2 * i_no + i_dir
                d_e[i_gl] = desl[conec[i_elem,i_gl] - 1]
                
        # Coordenadas dos nós do elemento
        x = np.zeros(n_nos_elem, dtype = float)
        y = np.zeros(n_nos_elem, dtype = float)
        for i_no in range(0,n_nos_elem):
            x[i_no] = coord[inc[i_elem,i_no] - 1, 0]
            y[i_no] = coord[inc[i_elem,i_no] - 1, 1]
        
        # Define o material
        i_mat = material[i_elem] - 1
        
        # Calcula a matriz constitutiva "D" do elemento
        mat_D = matriz_constitutiva(tipo_EP, poisson[i_mat], young[i_mat])
        
        # Calcula as deformações e tensões nos nós 
        for i_no_elem in range(0,n_nos_elem):
            
            # Coordenadas dos pontos dos nós dos elementos
            csi = coord_adim[i_no_elem,0] 
            eta = coord_adim[i_no_elem,1]
            #print("csi, eta: ", csi, eta)
            
            # Calcula as derivadas das funções de forma 
            # para os pontos de Gauss csi e eta
            dfi = der_funcoes_forma(tipo_elemento, n_nos_elem, csi, eta,)
            dfi_dcsi = dfi[:,0]
            dfi_deta = dfi[:,1]
            
            # Calcula a matriz jacobiana
            mat_j = np.zeros((2,2), dtype = float)
            for i_no in range(0,n_nos_elem):
                mat_j[0,0] += dfi_dcsi[i_no] * x[i_no]
                mat_j[0,1] += dfi_dcsi[i_no] * y[i_no]  
                mat_j[1,0] += dfi_deta[i_no] * x[i_no] 
                mat_j[1,1] += dfi_deta[i_no] * y[i_no]  
            
            # Calcula a inversa da matriz jacobiana
            inv_j = np.linalg.inv(mat_j)
            dcsi_dx = inv_j[0,0]; deta_dx = inv_j[0,1]
            dcsi_dy = inv_j[1,0]; deta_dy = inv_j[1,1]
            
            # Calcula a matriz de relações cinemática "mat_B"
            mat_B = np.zeros((3,2*n_nos_elem), dtype = float)
            for i_no in range(0,n_nos_elem):
                dN_dx = dfi_dcsi[i_no]*dcsi_dx + dfi_deta[i_no]*deta_dx
                dN_dy = dfi_dcsi[i_no]*dcsi_dy + dfi_deta[i_no]*deta_dy
                mat_B[0, 2*i_no + 0] = dN_dx
                mat_B[1, 2*i_no + 1] = dN_dy
                mat_B[2, 2*i_no + 0] = dN_dy
                mat_B[2, 2*i_no + 1] = dN_dx
                
            # Calcula as deformções no nó
            eps_no = np.zeros((3), dtype = float)
            eps_no = np.dot(mat_B,d_e)
            
            # Calcula as tensões no nó
            sig_no = np.zeros((3), dtype = float)
            sig_no = np.dot(mat_D,eps_no)
            
            # Armazena as deformações no vetor de deformações globais (número de nós)            
            eps_x[inc[i_elem,i_no_elem] - 1] += eps_no[0]
            eps_y[inc[i_elem,i_no_elem] - 1] += eps_no[1]
            gama_xy[inc[i_elem,i_no_elem] - 1] += eps_no[2]
            
            # Armazena as tensões no vetor de tensões globais (número de nós)            
            sig_x[inc[i_elem,i_no_elem] - 1] += sig_no[0]
            sig_y[inc[i_elem,i_no_elem] - 1] += sig_no[1]
            tal_xy[inc[i_elem,i_no_elem] - 1] += sig_no[2]
                        
            # Vetor auxiliar - para contabilizar quantos elementos possuem o mesmo nó
            v_count[inc[i_elem,i_no_elem] - 1] += 1
    
    # Calcula a média dos valores nodais
    for i_no in range(0,n_nos):
        # Deformações            
        eps_x[i_no]   = eps_x[i_no]   / v_count[i_no]
        eps_y[i_no]   = eps_y[i_no]   / v_count[i_no]
        gama_xy[i_no] = gama_xy[i_no] / v_count[i_no]
        
        # Tensões            
        sig_x[i_no]  = sig_x[i_no]  / v_count[i_no]
        sig_y[i_no]  = sig_y[i_no]  / v_count[i_no]
        tal_xy[i_no] = tal_xy[i_no] / v_count[i_no]        
            
    return eps_x, eps_y, gama_xy, sig_x, sig_y, tal_xy
(eps_x, eps_y, gama_xy, 
 sig_x, sig_y, tal_xy) = PosProcessamento(nnos, nelems, tipo_elemento,
                                         n_nos_elem, tipo_EP, conec, desl,
                                         coord, inc, material, poisson, young)

print("sig_x: ", sig_x)

def AcadView(nnos, nelems, n_nos_elem, coord, tipo_elemento, inc, desl,
             eps_x, eps_y, gama_xy, sig_x, sig_y, tal_xy):

    with open("Output.ogl", "w", encoding="utf-8") as arq:
        
        arq.write("arquivo de pós-processamento\n")
        arq.write("\n")
        arq.write("n.nos n.elem n.listas\n")
        arq.write("#\n")
        arq.write(f"    {nnos}      {nelems}    {1}""\n")
        arq.write("\n")
        
        arq.write("coordx coordy coordz deslx delsy deslz\n")
        arq.write("#\n")
        
        for i_no in range(0,nnos):
            arq.write(f" {coord[i_no,0]:4e} {coord[i_no,1]:4e} {0.0:4e} {0.0:4e} {0.0:4e} {0.0:4e}""\n")
        arq.write("\n")

        arq.write("tpelem (1 - barra / 2 - triang / 3 - quad) grauaprox nó1 nó2...non\n")
        arq.write("#\n")    
        
        #Adaptação para o AcadView
        if (tipo_elemento == 1):
            tipo_elem = 3
            if (n_nos_elem == 4):
                grauaprox = 1
            if (n_nos_elem == 8):
                grauaprox = 2
            if (n_nos_elem == 9):
                grauaprox = 2
        elif (tipo_elemento == 2):
            tipo_elem = tipo_elemento
            if (n_nos_elem == 3):
                grauaprox = 1
            if (n_nos_elem == 6):
                grauaprox = 2
            if (n_nos_elem == 10):
                grauaprox = 3
        
        for i_elem in range(0, nelems):
            arq.write(f" {tipo_elem} {grauaprox}")
            for i_no in range(0,n_nos_elem):
                arq.write(f" {inc[i_elem,i_no]}")
            arq.write("\n")
        arq.write("\n")

        arq.write("Deslocamentos_x\n")
        arq.write("#\n")
        arq.write("desl_x\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {desl[2*i_no]:4e}""\n")
        arq.write("\n")
        
        arq.write("Deslocamentos_y\n")
        arq.write("#\n")
        arq.write("desl_y\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {desl[2*i_no+1]:4e}""\n")
        arq.write("\n")
        
        arq.write("Deformacoes_x\n")
        arq.write("#\n")
        arq.write("eps_x\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {eps_x[i_no]:4e}""\n")
        arq.write("\n")
        
        arq.write("Deformacoes_y\n")
        arq.write("#\n")
        arq.write("eps_y\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {eps_y[i_no]:4e}""\n")
        arq.write("\n")
        
        arq.write("Deformacoes_xy\n")
        arq.write("#\n")
        arq.write("gama_xy\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {gama_xy[i_no]:4e}""\n")
        arq.write("\n")
        
        arq.write("Tensoes_x\n")
        arq.write("#\n")
        arq.write("sig_x\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {sig_x[i_no]:4e}""\n")
        arq.write("\n")
        
        arq.write("Tensoes_y\n")
        arq.write("#\n")
        arq.write("sig_y\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {sig_y[i_no]:4e}""\n")
        arq.write("\n")
        
        arq.write("Tensoes_xy\n")
        arq.write("#\n")
        arq.write("tal_xy\n")
        for i_no in range(0,nnos):
            arq.write(f" {desl[2*i_no]:4e} {desl[2*i_no+1]:4e} {0.0:4e} {tal_xy[i_no]:4e}""\n")
        arq.write("\n")       
    return
AcadView = AcadView(nnos, nelems, n_nos_elem, coord, tipo_elemento, inc, desl,
                    eps_x, eps_y, gama_xy, sig_x, sig_y, tal_xy)