import subprocess
from argparse import ArgumentParser


def load_instance(input_file_name):

    with open(input_file_name, "r") as f:
        parts = f.read().split()

    iterator = iter(parts)
    n = int(next(iterator))
    m = int(next(iterator))

    edges1 = [set() for _ in range(n)]
    edges2 = [set() for _ in range(n)]

    for _ in range(m):
        u, v = int(next(iterator)), int(next(iterator))
        edges1[u].add(v)
        edges1[v].add(u)

    for _ in range(m):
        u, v = int(next(iterator)), int(next(iterator))
        edges2[u].add(v)
        edges2[v].add(u)

    return n, edges1, edges2


def encode(instance):
    n, edges1, edges2 = instance
    cnf = []

    def identifier(u, v):
        return u * n + v + 1

    e_count1 = 0
    for neighbors in edges1:
        e_count1 += len(neighbors)

    e_count2 = 0
    for neighbors in edges2:
        e_count2 += len(neighbors)

    if e_count1 != e_count2:
        return ([[0]], 0)

    for u in range(n):
        cnf.append([identifier(u, v) for v in range(n)] + [0])
        for v1 in range(n):
            for v2 in range(v1 + 1, n):
                cnf.append([-identifier(u, v1), -identifier(u, v2), 0])

    for v in range(n):
        cnf.append([identifier(u, v) for u in range(n)] + [0])
        for u1 in range(n):
            for u2 in range(u1 + 1, n):
                cnf.append([-identifier(u1, v), -identifier(u2, v), 0])

    """
    vezmeme vsechny hrany (u1, u2) a kazdy mozny obraz u1, plati ze obraz u2 v druhem grafu se zobrazi na nektereho souseda v1
    """
    for u1 in range(n):
        for u2 in edges1[u1]:
            for v1 in range(n):
                cnf.append([-identifier(u1, v1)] + [identifier(u2, v2)
                           for v2 in edges2[v1]] + [0])

    return (cnf, n*n)


def call_solver(cnf, nr_vars, output_name, solver_name, verbosity):
    # print CNF into formula.cnf in DIMACS format
    with open(output_name, "w") as file:
        file.write("p cnf " + str(nr_vars) + " " + str(len(cnf)) + '\n')
        for clause in cnf:
            file.write(' '.join(str(lit) for lit in clause) + '\n')

    # call the solver and return the output
    return subprocess.run(['./' + solver_name, '-model', '-verb=' + str(verbosity), output_name], stdout=subprocess.PIPE)


def print_result(result, n):
    for line in result.stdout.decode('utf-8').split('\n'):
        # print the whole output of the SAT solver to stdout, so you can see the raw output for yourself
        print(line)

    # check the returned result
    if (result.returncode == 20):       # returncode for SAT is 10, for UNSAT is 20
        return

    # parse the model from the output of the solver
    # the model starts with 'v'
    model = []
    for line in result.stdout.decode('utf-8').split('\n'):
        # there might be more lines of the model, each starting with 'v'
        if line.startswith("v"):
            vars = line.split(" ")
            vars.remove("v")
            model.extend(int(v) for v in vars)
    model.remove(0)  # 0 is the end of the model, just ignore it

    print()
    print("##################################################################")
    print("###########[ Isomorphism G1 to G2 ]###########")
    print("##################################################################")
    print()

    for x in model:
        if x > 0:
            id = x - 1
            u = id // n
            v = id % n
            print(f"G1 {u} -> G2 {v}")


if __name__ == "__main__":

    parser = ArgumentParser()

    parser.add_argument(
        "-i",
        "--input",
        default="input.in",
        type=str,
        help=(
            "The instance file."
        ),
    )
    parser.add_argument(
        "-o",
        "--output",
        default="formula.cnf",
        type=str,
        help=(
            "Output file for the DIMACS format (i.e. the CNF formula)."
        ),
    )
    parser.add_argument(
        "-s",
        "--solver",
        default="glucose",
        type=str,
        help=(
            "The SAT solver to be used."
        ),
    )
    parser.add_argument(
        "-v",
        "--verb",
        default=1,
        type=int,
        choices=range(0, 2),
        help=(
            "Verbosity of the SAT solver used."
        ),
    )
    args = parser.parse_args()

    # get the input instance
    instance = load_instance(args.input)

    # encode the problem to create CNF formula
    cnf, nr_vars = encode(instance)

    # call the SAT solver and get the result
    result = call_solver(cnf, nr_vars, args.output, args.solver, args.verb)

    # interpret the result and print it in a human-readable format
    print_result(result, instance[0])
