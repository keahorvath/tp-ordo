from ortools.sat.python import cp_model
import highspy


# Données de l'atelier
N, M, T = 4, 3, 3
L = (10, 10, 10)
p = ((1, 2), (2, 1), (1, 1), (2, 1))
compat = (
    ((0, 1), (1,)),    # P1 : O_12 uniquement sur M2
    ((1, 2), (0,)),    # P2
    ((0, 2), (1,)),    # P3
    ((2,),   (0, 1)),  # P4
)

# A FAIRE : 
# Recopier la solution x[i][t] trouvée à la Question 2
x_sol = (
    (0, 0, 0),
    (0, 0, 0),
    (0, 0, 0),
    (0, 0, 0),
)


# A FAIRE : finir d'implémenter une des trois méthodes suivantes (ou les trois!)

def verifier_ordonnancement_time_indexed(t):
    model = highspy.Highs()
    model.setOptionValue("output_flag", False)

    # Dictionnaire des opérations actives : ops[i, j] = (durée D_ij, machines compatibles M_ij)
    ops = {}
    for i in range(N):
        if x_sol[i][t] > 0:
            for j in range(len(p[i])):
                D = p[i][j] * x_sol[i][t]
                if D > L[t]:
                    return False
                ops[i, j] = (D, compat[i][j])

    if not ops:
        return True
    
    ### Création des variables
    w = {}  # w[i, j, m, tau] : 1 si O_{ij} démarre à l'instant tau sur la machine m, 0 sinon
    for (i, j), (D, M_ij) in ops.items():
        for m in M_ij:
            for tau in range(L[t] - D + 1):
                w[i, j, m, tau] = model.addVariable(lb=0, ub=1, type=highspy.HighsVarType.kInteger)

    ### Création des contraintes
    # 1 : Exécution unique sur une machine compatible et dans [0, L_t]
    # A FAIRE

    # 2 : Précédence stricte des gammes (O_{i,j} -> O_{i,j+1})
    # A FAIRE

    # 3 : Capacité unitaire (non-chevauchement) sur chaque machine m à chaque instant tau
    # A FAIRE


    ### Résolution
    model.run()
    return model.getModelStatus() == highspy.HighsModelStatus.kOptimal

def verifier_ordonnancement_disjonctif(t):
    model = highspy.Highs()
    model.setOptionValue("output_flag", False)

    # Dictionnaire des opérations actives : ops[i, j] = (durée D_ij, machines compatibles M_ij)
    ops = {}
    for i in range(N):
        if x_sol[i][t] > 0:
            for j in range(len(p[i])):
                D = p[i][j] * x_sol[i][t]
                if D > L[t]:
                    return False
                ops[i, j] = (D, compat[i][j])

    if not ops:
        return True

    ### Création des variables
    S = {}  # S[i, j] : date de début de O_{ij}
    w = {}  # w[i, j, m] : 1 si O_{ij} est affectée à la machine m, 0 sinon
    for (i, j), (D, M_ij) in ops.items():
        S[i, j] = model.addVariable(lb=0, ub=L[t] - D, type=highspy.HighsVarType.kContinuous)
        for m in M_ij:
            w[i, j, m] = model.addVariable(lb=0, ub=1, type=highspy.HighsVarType.kInteger)

    ### Création des contraintes
    # 1 : Affectation unique à une machine compatible
    # A FAIRE

    # 2 : Précédence stricte des gammes (O_{i,j} -> O_{i,j+1})
    # A FAIRE

    # 3 : Disjonctions Big-M sur machines partagées
    # A FAIRE


    ### Résolution
    model.run()
    return model.getModelStatus() == highspy.HighsModelStatus.kOptimal

def verifier_ordonnancement_cpsat(t):
    model = cp_model.CpModel()
    
    S = {}                # Dates de début S[i, j]
    w = {}                # Booléens d'affectation w[i, j, m]
    machine_intervals = {m: [] for m in range(M)}
    
    ### Création des variables S_{ij}, w_{ijm} et des intervalles optionnels
    for i in range(N):
        if x_sol[i][t] > 0:
            for j in range(len(p[i])):
                D = p[i][j] * x_sol[i][t]
                if D > L[t]:
                    return False
                S[i, j] = model.NewIntVar(0, L[t] - D, f"S_{i}_{j}")
                
                for m in compat[i][j]:
                    w[i, j, m] = model.NewBoolVar(f"w_{i}_{j}_{m}")
                    opt_int = model.NewOptionalIntervalVar(
                        S[i, j], D, S[i, j] + D, w[i, j, m], f"int_{i}_{j}_{m}"
                    )
                    machine_intervals[m].append(opt_int)

    ### Création des contraintes
    # 1 : Choix exclusif d'une machine compatible 
    # A FAIRE (utiliser model.AddExactlyOne(...))

    # 2 : Contraintes de précédence des gammes
    # A FAIRE (utiliser model.Add(...))

    # 3 : Non-chevauchement sur chaque machine
    # A FAIRE (utiliser model.AddNoOverlap(...))


    ### Résolution
    solver = cp_model.CpSolver()
    status = solver.Solve(model)
    return status in (cp_model.OPTIMAL, cp_model.FEASIBLE)


# On vérifie la réalisabilité de la solution trouvée précédemment sur chaque pas de temps
for t in range(T):
    lots_t = tuple(x_sol[i][t] for i in range(N))
    # A FAIRE : Décommenter la version que vous avez implémentée
    faisable = verifier_ordonnancement_time_indexed(t)
    #faisable = verifier_ordonnancement_disjonctif(t)
    #faisable = verifier_ordonnancement_cpsat(t)

    print(f"Période t={t+1} (lots {lots_t}) -> Faisable : {faisable}")


