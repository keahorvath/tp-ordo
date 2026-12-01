import highspy

# ==============================================================================
# 1. DONNÉES DE L'INSTANCE (T=3, M=3, N=4)
# ==============================================================================
N = 4  # Nombre de produits (0: P1, 1: P2, 2: P3, 3: P4)
T = 3  # Nombre de périodes (0: t=1, 1: t=2, 2: t=3)

# Demandes d[i][t]
d = (
    (2, 2, 1),  # P1
    (1, 2, 2),  # P2
    (1, 0, 3),  # P3
    (0, 2, 1),  # P4
)

# Coûts unitaires de production c[i][t]
c = (
    (3, 3, 6),  # P1
    (4, 4, 6),  # P2
    (2, 3, 4),  # P3
    (5, 5, 7),  # P4
)

# Coûts fixes de lancement f[i] et coûts unitaires de stockage h[i]
f = (10, 12, 10, 15)
h = (2, 2, 1, 3)

# ==============================================================================
# 2. CONSTRUCTION DU MODÈLE MILP AVEC HIGHSPY
# ==============================================================================
model = highspy.Highs()
model.setOptionValue("output_flag", False)  # Désactive les logs verbeux de HiGHS

inf = highspy.kHighsInf

# Dictionnaires pour stocker les variables
x = {}  # Taille des lots (entières >= 0)
y = {}  # Lancements (binaires {0, 1})
I = {}  # Stocks en fin de période (continues >= 0)

for i in range(N):
    for t in range(T):
        # Borne supérieure Big-M : demande cumulée de t à T-1
        M_it = sum(d[i][k] for k in range(t, T))
        
        x[i, t] = model.addVariable(lb=0, ub=M_it, obj=c[i][t], type=highspy.HighsVarType.kInteger)
        y[i, t] = model.addVariable(lb=0, ub=1, obj=f[i], type=highspy.HighsVarType.kInteger)
        I[i, t] = model.addVariable(lb=0, ub=inf, obj=h[i], type=highspy.HighsVarType.kContinuous)

# ==============================================================================
# 3. AJOUT DES CONTRAINTES
# ==============================================================================

### A COMPLETER 
# Syntaxe : model.addConstr(....)

# ==============================================================================
# 4. RÉSOLUTION ET AFFICHAGE DES RÉSULTATS
# ==============================================================================
model.run()

status = model.getModelStatus()
print(f"Statut de résolution : {model.modelStatusToString(status)}")
print(f"Coût total optimal   : {model.getObjectiveValue():.2f}\n")

# Récupération des valeurs optimales des variables
sol = model.getSolution().col_value

print(f"{'Produit':<8} | {'t=1 (x / I)':<14} | {'t=2 (x / I)':<14} | {'t=3 (x / I)':<14}")
print("-" * 58)
x_val = []
for i in range(N):
    row_str = f"P{i+1:<7} | "
    ligne_x = []
    for t in range(T):
        val_x = round(sol[x[i, t].index])
        val_I = round(sol[I[i, t].index])
        row_str += f"x={val_x:<2} / I={val_I:<2}   | "
        ligne_x.append(val_x)
    x_val.append(ligne_x)
    print(row_str)

