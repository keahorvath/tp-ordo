import highspy

# ==============================================================================
# 1. DONNÉES DE L'INSTANCE (T=3, M=3, N=4)
# ==============================================================================
N = 4
M = 3
T = 3
L = (10, 10, 10)  # Capacité temporelle de chaque période

d = (
    (2, 2, 1),  # P1
    (1, 2, 2),  # P2
    (1, 0, 3),  # P3
    (0, 2, 1),  # P4
)

c = (
    (3, 3, 6),  # P1
    (4, 4, 6),  # P2
    (2, 3, 4),  # P3
    (5, 5, 7),  # P4
)

f = (10, 12, 10, 15)
h = (2, 2, 1, 3)

# Durées opératoires unitaires p[i][j] et durée totale P_i de chaque gamme
p = (
    (1, 2),  # P1 -> somme = 3
    (2, 1),  # P2 -> somme = 3
    (1, 1),  # P3 -> somme = 2
    (2, 1),  # P4 -> somme = 3
)
P_tot = tuple(sum(p[i]) for i in range(N))

# ==============================================================================
# 2. CONSTRUCTION DU MODÈLE MILP RENFORCÉ AVEC HIGHSPY
# ==============================================================================
model = highspy.Highs()
model.setOptionValue("output_flag", False)
inf = highspy.kHighsInf

x, y, I = {}, {}, {}

for i in range(N):
    for t in range(T):
        M_it = sum(d[i][k] for k in range(t, T))
        x[i, t] = model.addVariable(lb=0, ub=M_it, obj=c[i][t], type=highspy.HighsVarType.kInteger)
        y[i, t] = model.addVariable(lb=0, ub=1, obj=f[i], type=highspy.HighsVarType.kInteger)
        I[i, t] = model.addVariable(lb=0, ub=inf, obj=h[i], type=highspy.HighsVarType.kContinuous)

# Contraintes classiques (stocks + couplage lancement)

### COPIER CONTRAINTES Q1

# --- NOUVELLES CONTRAINTES (QUESTION 2) ---

### A COMPLETER


# ==============================================================================
# 3. RÉSOLUTION ET AFFICHAGE
# ==============================================================================
model.run()

print(f"Statut de résolution : {model.modelStatusToString(model.getModelStatus())}")
print(f"Coût total optimal   : {model.getObjectiveValue():.2f}\n")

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
