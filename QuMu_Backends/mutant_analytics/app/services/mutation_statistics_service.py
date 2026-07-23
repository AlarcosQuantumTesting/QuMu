import csv
import sys
from typing import List

ALIVE = "Alive"
DEAD = "Killed"
ZOMBIE = "Zombie"

class MutationStatistics:
    def __init__(self, csv_path: str = None):
        """
        Inicializa la clase con una killing matrix.

        Args:
            csv_path: Ruta al archivo CSV con la killing matrix (opcional)
        """
        # Matriz de muertes: 1 si el test mata (Killed) al mutante, 0 en caso contrario.
        self.matrix: List[List[int]] = []
        # Matriz de zombies: 1 si el resultado del test es Zombie (muerte probabilística,
        # dentro del rango tolerado + zombie). Se mantiene separada de las muertes limpias.
        self.zombie_matrix: List[List[int]] = []
        self.mutant_ids: List[str] = []
        # Operador de mutación que generó cada mutante (misma indexación que las matrices).
        self.operators: List[str] = []
        self.test_cols: List[str] = []

        if csv_path:
            self.load_killing_matrix(csv_path)

    def load_killing_matrix(self, csv_path: str):
        """Carga la killing matrix desde un archivo CSV.

        Cada celda puede valer 'Killed', 'Alive' o 'Zombie'. Las muertes limpias
        (Killed) alimentan la matriz binaria clásica; los zombies se registran en
        una matriz paralela para poder tratarlos de forma diferenciada."""
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            rows = list(reader)

        meta_cols = {"Mutant ID", "Operator"}
        test_cols = [c for c in rows[0].keys() if c not in meta_cols]

        mutant_ids = []
        operators = []
        matrix = []
        zombie_matrix = []

        for row in rows:
            mutant_ids.append(row["Mutant ID"])
            operators.append((row.get("Operator") or "N/A").strip() or "N/A")
            matrix.append([
                1 if row[test] == DEAD else 0
                for test in test_cols
            ])
            zombie_matrix.append([
                1 if row[test] == ZOMBIE else 0
                for test in test_cols
            ])

        self.matrix = matrix
        self.zombie_matrix = zombie_matrix
        self.mutant_ids = mutant_ids
        self.operators = operators
        self.test_cols = test_cols

        return matrix, mutant_ids, test_cols


    # --------------------------------------------------
    # 1. Mutation Score
    # --------------------------------------------------

    def mutation_score(self):
        """Calcula el mutation score (porcentaje de mutantes matados)."""
        if not self.matrix:
            return {"percentage": 0.0, "killed": 0, "total": 0}
        
        killed = sum(1 for row in self.matrix if sum(row) > 0)
        total = len(self.matrix)
        percentage = killed / total if total > 0 else 0.0
        return {"percentage": percentage, "killed": killed, "total": total}


    # --------------------------------------------------
    # 2. Kill Rate por test
    # --------------------------------------------------

    def kill_rate_per_test(self):
        """Calcula el kill rate de cada test (cuántos mutantes mata cada test)."""
        if not self.matrix:
            return {}
        
        num_mutants = len(self.matrix)
        num_tests = len(self.matrix[0])

        stats = {}
        for j in range(num_tests):
            killed = sum(self.matrix[i][j] for i in range(num_mutants))
            test_name = self.test_cols[j] if j < len(self.test_cols) else str(j)
            percentage = killed / num_mutants if num_mutants > 0 else 0.0
            stats[test_name] = {"percentage": percentage, "killed": killed, "total": num_mutants}

        # Ordenar por porcentaje de mayor a menor
        sorted_stats = dict(sorted(stats.items(), key=lambda x: x[1]["percentage"], reverse=True))
        return sorted_stats


    # --------------------------------------------------
    # 3. Kill Rate por mutante
    # --------------------------------------------------

    def kill_rate_per_mutant(self):
        """Calcula el kill rate de cada mutante (por cuántos tests es matado)."""
        if not self.matrix:
            return {}
        
        num_tests = len(self.matrix[0])
        stats = {}

        for i, row in enumerate(self.matrix):
            killed = sum(row)
            mutant_id = self.mutant_ids[i] if i < len(self.mutant_ids) else str(i)
            percentage = killed / num_tests if num_tests > 0 else 0.0
            stats[mutant_id] = {"percentage": percentage, "killed": killed, "total": num_tests}

        # Ordenar por porcentaje de mayor a menor
        sorted_stats = dict(sorted(stats.items(), key=lambda x: x[1]["percentage"], reverse=True))
        return sorted_stats


    # --------------------------------------------------
    # 4. Mutantes casi nunca muertos
    # --------------------------------------------------

    def rarely_killed_mutants(self, threshold: float = 0.05):
        """Identifica mutantes que casi nunca son matados (kill rate <= threshold)."""
        if not self.matrix:
            return []
        
        # Crear lista con mutante_id y su porcentaje de muertes
        mutants_with_rate = []
        for i, row in enumerate(self.matrix):
            num_tests = len(row)
            if num_tests > 0:
                percentage = sum(row) / num_tests
                if percentage <= threshold:
                    mutants_with_rate.append((self.mutant_ids[i], percentage))
        
        # Ordenar por porcentaje de menor a mayor (primero el que menos ha muerto)
        mutants_with_rate.sort(key=lambda x: x[1])
        
        # Devolver solo los IDs ordenados
        return [mutant_id for mutant_id, _ in mutants_with_rate]


    # --------------------------------------------------
    # 5. Mutantes subsumidos
    # --------------------------------------------------

    def subsumed_mutants(self):
        """Identifica mutantes subsumidos (mutantes cuyo patrón de muerte está
        completamente contenido en otro mutante, por lo que son redundantes)."""
        if not self.matrix:
            return []
        
        n = len(self.matrix)

        # 1. Encontrar el subsumidor directo ("padre") para cada mutante j.
        # Guardaremos el índice del padre en parent[j].
        parent = {}
        for j in range(n):
            tests_j = {self.test_cols[k] for k in range(len(self.matrix[j])) if self.matrix[j][k] == 1}
            if not tests_j:
                continue # Si nunca muere, no está subsumido por un mutante muerto
            
            best_i = None
            best_i_size = float('inf')
            
            for i in range(n):
                if i == j:
                    continue
                tests_i = {self.test_cols[k] for k in range(len(self.matrix[i])) if self.matrix[i][k] == 1}
                if not tests_i:
                    continue
                
                # Un mutante j (más fácil de matar) es subsumido por i (más difícil de matar)
                # si los tests que matan a i son un subconjunto de los tests que matan a j.
                if tests_i.issubset(tests_j):
                    # Para evitar ciclos y asegurar una ordenación estricta:
                    # i puede subsumir a j si es un subconjunto estricto, o del mismo tamaño pero con menor índice.
                    if len(tests_i) < len(tests_j) or (len(tests_i) == len(tests_j) and i < j):
                        # Buscamos el subsumidor que sea lo más específico/difícil de matar posible (menor tamaño de tests)
                        if len(tests_i) < best_i_size:
                            best_i = i
                            best_i_size = len(tests_i)
                        elif len(tests_i) == best_i_size and (best_i is None or i < best_i):
                            best_i = i
            
            if best_i is not None:
                parent[j] = best_i
        
        # 2. Resolver las cadenas de subsumisión al representante final no redundante (raíz).
        details = []
        for j in range(n):
            if j not in parent:
                continue
            
            curr = j
            visited = set()
            while curr in parent:
                if curr in visited:
                    break
                visited.add(curr)
                curr = parent[curr]
            
            root = curr
            
            # Si el representante final es diferente del propio j, creamos el detalle
            if root != j:
                tests_j = {self.test_cols[k] for k in range(len(self.matrix[j])) if self.matrix[j][k] == 1}
                tests_root = {self.test_cols[k] for k in range(len(self.matrix[root])) if self.matrix[root][k] == 1}
                
                reason = f"Cualquier caso de prueba que mata al Mutante {self.mutant_ids[root]} ({len(tests_root)} test/s) mata también al Mutante {self.mutant_ids[j]} ({len(tests_j)} test/s)."
                details.append({
                    "redundant_mutant": self.mutant_ids[j],
                    "subsumed_by": self.mutant_ids[root],
                    "reason": reason
                })
                    
        return details


    # --------------------------------------------------
    # 6. Tests con muertes únicas
    # --------------------------------------------------

    def tests_with_unique_kills(self):
        """Identifica tests que matan mutantes de forma única."""
        if not self.matrix:
            return {}
        
        num_mutants = len(self.matrix)
        num_tests = len(self.matrix[0])

        unique_kills = {self.test_cols[j]: [] for j in range(num_tests)}

        for i in range(num_mutants):
            killers = [j for j in range(num_tests) if self.matrix[i][j] == 1]

            if len(killers) == 1:
                test_idx = killers[0]
                unique_kills[self.test_cols[test_idx]].append(self.mutant_ids[i])

        return unique_kills


    # --------------------------------------------------
    # 7. Rankings por operador de mutación
    # --------------------------------------------------

    def _operator_aggregates(self):
        """Agrega, por operador de mutación, la clasificación global de sus
        mutantes.

        Se manejan DOS ejes independientes:

        1) Eje de muerte (para mutation score, kill rate y rankings letal/inocuo):
           particiona cada mutante en killed + alive, siendo total = killed + alive.
             - Killed: algún test lo mata de forma limpia.
             - Alive: ningún test lo mata. El zombie cuenta como VIVO aquí, porque
               no es una detección fiable.

        2) Eje de zombie (para las estadísticas específicas de zombies): un mutante
           "genera zombies" si tiene AL MENOS UN test en estado zombie, aunque
           otros tests lo maten. Por eso este conteo es independiente y puede
           solaparse con killed o con alive."""
        aggregates = {}
        for i, row in enumerate(self.matrix):
            operator = self.operators[i] if i < len(self.operators) else "N/A"
            zombie_row = self.zombie_matrix[i] if i < len(self.zombie_matrix) else []

            killed_by_any = sum(row) > 0
            # Un mutante genera zombies si CUALQUIER ejecución es zombie,
            # independientemente de que además lo maten otros tests.
            has_zombie = sum(zombie_row) > 0

            bucket = aggregates.setdefault(
                operator,
                {"killed": 0, "zombie": 0, "alive": 0, "total": 0}
            )
            bucket["total"] += 1

            # Eje de muerte (killed + alive = total; zombie cuenta como vivo).
            if killed_by_any:
                bucket["killed"] += 1
            else:
                bucket["alive"] += 1

            # Eje de zombie (independiente; puede solaparse con killed/alive).
            if has_zombie:
                bucket["zombie"] += 1

        return aggregates

    def operator_rankings(self):
        """Construye dos rankings de operadores según su tasa de muerte
        (killed / total de mutantes que genera el operador). El zombie cuenta
        como vivo (no muerto).

          - most_lethal_operators: operadores que más matan (mayor kill rate).
            Se excluyen los operadores con kill rate 0% (no matan nada), para no
            mezclar señales con los inocuos.
          - innocuous_operators: operadores inocuos, los que NO obtienen ninguna
            muerte (kill rate exactamente 0%). Suelen indicar mutaciones
            equivalentes o brechas de cobertura de ese operador.
        """
        if not self.matrix:
            return {"most_lethal_operators": [], "innocuous_operators": []}

        aggregates = self._operator_aggregates()

        stats = []
        for operator, data in aggregates.items():
            total = data["total"]
            kill_rate = data["killed"] / total if total > 0 else 0.0
            stats.append({
                "operator": operator,
                "total": total,
                "killed": data["killed"],
                "kill_rate": kill_rate,
            })

        # Más letales: solo los que matan algo (kill rate > 0), mayor primero.
        most_lethal = sorted(
            [s for s in stats if s["kill_rate"] > 0],
            key=lambda x: (x["kill_rate"], x["killed"]),
            reverse=True,
        )
        # Inocuos: solo los que no matan nada (kill rate == 0).
        innocuous = sorted(
            [s for s in stats if s["kill_rate"] == 0],
            key=lambda x: x["operator"],
        )

        return {
            "most_lethal_operators": most_lethal,
            "innocuous_operators": innocuous,
        }

    # --------------------------------------------------
    # 8. Estadísticas específicas de zombies
    # --------------------------------------------------

    def zombie_statistics(self):
        """Estadísticas dedicadas a los mutantes zombie (muertes probabilísticas).

        Aunque en el resto de métricas el zombie se trata como vivo, aquí se
        aísla porque es una señal valiosa: delata tests inestables/flaky,
        mutantes en el borde de detección o umbrales (tolerated/zombie error)
        mal calibrados.

        Devuelve:
          - zombie_summary: {total, zombie, percentage} a nivel global. Se
            cuentan TODOS los mutantes que tienen al menos una ejecución zombie,
            aunque otros tests los maten (un zombie sigue siendo una detección
            inestable que conviene vigilar). percentage = zombie / total.
          - unstable_operators: ranking de operadores por nº de mutantes que
            generan zombies (los que producen más mutaciones inestables). Se
            excluyen los que no producen ningún zombie.
        """
        if not self.matrix:
            return {
                "zombie_summary": {"total": 0, "zombie": 0, "percentage": 0.0},
                "unstable_operators": [],
            }

        aggregates = self._operator_aggregates()

        total_mutants = len(self.matrix)
        total_zombie = sum(data["zombie"] for data in aggregates.values())
        percentage = total_zombie / total_mutants if total_mutants > 0 else 0.0

        unstable = []
        for operator, data in aggregates.items():
            if data["zombie"] <= 0:
                continue
            total = data["total"]
            zombie_rate = data["zombie"] / total if total > 0 else 0.0
            unstable.append({
                "operator": operator,
                "total": total,
                "zombie": data["zombie"],
                "zombie_rate": zombie_rate,
            })

        # Más inestables primero: mayor nº de zombies; a igualdad, mayor tasa.
        unstable.sort(key=lambda x: (x["zombie"], x["zombie_rate"]), reverse=True)

        return {
            "zombie_summary": {
                "total": total_mutants,
                "zombie": total_zombie,
                "percentage": percentage,
            },
            "unstable_operators": unstable,
        }


# --------------------------------------------------
# Ejecución directa
# --------------------------------------------------

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python mutation_statistics.py killing_matrix.csv")
        sys.exit(1)

    stats = MutationStatistics(sys.argv[1])

    print("=== MUTATION TESTING STATISTICS ===")
    print()

    ms = stats.mutation_score()
    print(f"Mutation Score: {ms['percentage']:.4f} ({ms['killed']}/{ms['total']})")
    print()

    print("Kill Rate por test:")
    for test_name, data in stats.kill_rate_per_test().items():
        print(f"  Test {test_name}: {data['percentage']:.4f} ({data['killed']}/{data['total']})")
    print()

    print("Kill Rate por mutante:")
    for mutant_id, data in stats.kill_rate_per_mutant().items():
        print(f"  Mutant {mutant_id}: {data['percentage']:.4f} ({data['killed']}/{data['total']})")
    print()

    print("Mutantes casi nunca muertos (<= 5%):")
    print(stats.rarely_killed_mutants())
    print()

    print("Mutantes subsumidos:")
    print(stats.subsumed_mutants())
    print()

    print("Tests con muertes únicas:")
    unique = stats.tests_with_unique_kills()
    for test, muts in unique.items():
        if muts:
            print(f"  Test {test}: mata únicamente a mutantes {muts}")
    print()

    rankings = stats.operator_rankings()
    print("Operadores que más matan (kill rate > 0):")
    for op in rankings["most_lethal_operators"]:
        print(f"  {op['operator']}: kill rate {op['kill_rate']:.4f} "
              f"(killed {op['killed']}/{op['total']})")
    print()

    print("Operadores inocuos (kill rate == 0):")
    for op in rankings["innocuous_operators"]:
        print(f"  {op['operator']}: kill rate {op['kill_rate']:.4f} "
              f"(killed {op['killed']}/{op['total']})")
    print()

    zombies = stats.zombie_statistics()
    zs = zombies["zombie_summary"]
    print(f"Zombies (tratados como vivos en el resto de métricas): "
          f"{zs['zombie']}/{zs['total']} ({zs['percentage']:.4f})")
    print("Operadores inestables (más zombies):")
    for op in zombies["unstable_operators"]:
        print(f"  {op['operator']}: {op['zombie']}/{op['total']} zombies "
              f"(zombie rate {op['zombie_rate']:.4f})")
