from z3 import *

# Funzione per risoluzione del Counting Game
def CountingStrategy(numbers, goal):
    # Dichiaro le variabili per la soluzione finale
    best_model = None
    best_len = -1
    min_dist = float('inf')

    # Iterazione di estrazione da 2 a 6 numeri
    for length in range(2, 7):
        s = Solver()

        # Dichiaro le liste per indici, valori estratti, 
        # operazioni usate e accumulatori dei risiultati ottenuti
        idxs = [Int(f'idx_{i}') for i in range(length)]
        vals = [Int(f'val_{i}') for i in range(length)]
        ops = [Int(f'op_{i}') for i in range(length - 1)]
        accs = [Int(f'acc_{i}') for i in range(length)]

        # Impongo una estrazione di valori distinti
        s.add(Distinct(idxs))
        for i in range(length):
            # Impongo indici entro l'intervallo da 0 a 5
            s.add(idxs[i] >= 0)
            s.add(idxs[i] < 6)
            
            # Mappatura dei valori
            expr = numbers[5]
            for k in range(4, -1, -1):
                expr = If(idxs[i] == k, numbers[k], expr)
            s.add(vals[i] == expr)

        s.add(accs[0] == vals[0])

        # Impostazione delle operazioni
        for i in range(length - 1):
            op = ops[i]
            prev = accs[i]
            curr = vals[i+1]
            res = accs[i+1]
            
            s.add(op >= 0)
            s.add(op <= 3)

            # Vincolo per la divisione
            valid_div = And(curr != 0, prev % curr == 0)
            
            s.add(res == If(op == 0, prev + curr,
                         If(op == 1, prev - curr,
                         If(op == 2, prev * curr,
                         prev / curr))))
            
            s.add(Implies(op == 3, valid_div))

        # Verifico la soluzione del gioco in base alla distanza
        dist = Int('dist')
        final = accs[length - 1]
        s.add(dist == If(final > goal, final - goal, goal - final))
        
        # Dichiaro la miglior soluzione iniziale
        curr_best_len_model = None
        curr_best_len_min_dist = float('inf')

        while s.check() == sat:
            m = s.model()
            d = int(str(m[dist]))
            
            curr_best_len_model = m
            curr_best_len_min_dist = d

            # Se distanza nulla, allora ho raggiunto il numero finale
            if d == 0:
                break 
            
            s.add(dist < d)
            
        # Riassagno il modello della soluzione
        if curr_best_len_model is not None:
            if curr_best_len_min_dist < min_dist:
                min_dist = curr_best_len_min_dist
                best_model = curr_best_len_model
                best_len = length
            
            if min_dist == 0:
                break

    if best_model:
        def get_val(name): 
            return int(str(best_model[Int(name)]))
        
        # Stampa della soluzione migliore
        op_map = {0: '+', 1: '-', 2: '*', 3: '/'}
        
        val0 = get_val(f'val_0')
        print(f"Initial number: {val0}")
        
        for i in range(best_len - 1):
            op_val = get_val(f'op_{i}')
            next_val = get_val(f'val_{i+1}')
            res_val = get_val(f'acc_{i+1}')
            
            print(f"Step {i+1}: operation {op_map[op_val]} with number {next_val} -> result {res_val}")
            
        final_acc = get_val(f'acc_{best_len-1}')
        print(f"Final number: {final_acc}")
        print(f"Distance from goal: {min_dist}")
    else:
        print("No solution found.")


CountingStrategy([1, 3, 5, 8, 10, 50], 462)